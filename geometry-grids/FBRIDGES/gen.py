#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import random
import sys
from decimal import Decimal, ROUND_HALF_UP, getcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

getcontext().prec = 50

SAMPLE = """5
3 N 1 2 1
2 S 2 2
3
1 N 1
1 S 1
3
1 S 1
1 N 1
-1
"""


def parse_cases(text):
    tokens = text.split()
    pos = 0
    cases = []
    while pos < len(tokens):
        river_width = int(tokens[pos])
        pos += 1
        if river_width < 0:
            break
        north_count = int(tokens[pos])
        north_orient = tokens[pos + 1]
        pos += 2
        north_radii = [int(tokens[pos + k]) for k in range(north_count)]
        pos += north_count
        south_count = int(tokens[pos])
        south_orient = tokens[pos + 1]
        pos += 2
        south_radii = [int(tokens[pos + k]) for k in range(south_count)]
        pos += south_count
        cases.append((river_width, north_orient, north_radii, south_orient, south_radii))
    return cases


def shore_height_decimal(center, radius, sign, pos_x):
    delta = pos_x - center
    inside = radius * radius - delta * delta
    if inside <= 0:
        return Decimal(0)
    return sign * inside.sqrt()


def shore_height_float(center, radius, sign, pos_x):
    delta = pos_x - center
    inside = radius * radius - delta * delta
    if inside <= 0.0:
        return 0.0
    return sign * math.sqrt(inside)


def solve_derivative_zero_float(c1, r1, c2, r2, left_x, right_x):
    lo = float(left_x)
    hi = float(right_x)
    if lo >= hi:
        return lo
    r1_sq = float(r1 * r1)
    r2_sq = float(r2 * r2)
    c1_f = float(c1)
    c2_f = float(c2)
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        d1 = mid - c1_f
        d2 = mid - c2_f
        s1 = r1_sq - d1 * d1
        s2 = r2_sq - d2 * d2
        if s1 <= 0.0:
            lo = mid
            continue
        if s2 <= 0.0:
            hi = mid
            continue
        deriv = d1 / math.sqrt(s1) + d2 / math.sqrt(s2)
        if deriv < 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def solve_derivative_zero_decimal(c1, r1, c2, r2, left_x, right_x):
    c1_d = Decimal(c1)
    r1_d = Decimal(r1)
    c2_d = Decimal(c2)
    r2_d = Decimal(r2)
    lo = Decimal(left_x)
    hi = Decimal(right_x)
    r1_sq = r1_d * r1_d
    r2_sq = r2_d * r2_d
    half = Decimal("0.5")
    for _ in range(140):
        mid = (lo + hi) * half
        d1 = mid - c1_d
        d2 = mid - c2_d
        s1 = r1_sq - d1 * d1
        s2 = r2_sq - d2 * d2
        if s1 <= 0:
            lo = mid
            continue
        if s2 <= 0:
            hi = mid
            continue
        deriv = d1 / s1.sqrt() + d2 / s2.sqrt()
        if deriv < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) * half


def exact_decimal_distance(river_width, c1, r1, s1, c2, r2, s2, pos_x):
    c1_d = Decimal(c1)
    r1_d = Decimal(r1)
    c2_d = Decimal(c2)
    r2_d = Decimal(r2)
    return (
        Decimal(river_width)
        + shore_height_decimal(c1_d, r1_d, Decimal(s1), pos_x)
        + shore_height_decimal(c2_d, r2_d, Decimal(s2), pos_x)
    )


def oracle_case(river_width, north_orient, north_radii, south_orient, south_radii):
    north_sign = 1 if north_orient == "N" else -1
    south_sign = 1 if south_orient == "S" else -1
    ni = 0
    si = 0
    nl = 0
    sl = 0
    nr = 2 * north_radii[0]
    sr = 2 * south_radii[0]
    ns = north_sign
    ss = south_sign
    best_dist = float(river_width)
    best_interval = None
    while ni < len(north_radii) and si < len(south_radii):
        r1 = north_radii[ni]
        r2 = south_radii[si]
        c1 = nl + r1
        c2 = sl + r2
        left_x = nl if nl > sl else sl
        right_x = nr if nr < sr else sr
        if left_x < right_x:
            if ns == -1 and ss == -1:
                x_star = solve_derivative_zero_float(c1, r1, c2, r2, left_x, right_x)
                dist = (
                    float(river_width)
                    + shore_height_float(c1, r1, -1.0, x_star)
                    + shore_height_float(c2, r2, -1.0, x_star)
                )
                if dist < best_dist:
                    best_dist = dist
                    best_interval = ("bisect", c1, r1, ns, c2, r2, ss, left_x, right_x)
            else:
                for edge_x in (left_x, right_x):
                    dist = (
                        float(river_width)
                        + shore_height_float(c1, r1, float(ns), float(edge_x))
                        + shore_height_float(c2, r2, float(ss), float(edge_x))
                    )
                    if dist < best_dist:
                        best_dist = dist
                        best_interval = ("point", c1, r1, ns, c2, r2, ss, edge_x, edge_x)
        if nr < sr:
            ni += 1
            ns = -ns
            if ni < len(north_radii):
                nl = nr
                nr = nl + 2 * north_radii[ni]
        elif sr < nr:
            si += 1
            ss = -ss
            if si < len(south_radii):
                sl = sr
                sr = sl + 2 * south_radii[si]
        else:
            ni += 1
            si += 1
            ns = -ns
            ss = -ss
            if ni < len(north_radii):
                nl = nr
                nr = nl + 2 * north_radii[ni]
            if si < len(south_radii):
                sl = sr
                sr = sl + 2 * south_radii[si]
    cents_float = best_dist * 100.0
    frac = cents_float - math.floor(cents_float)
    if best_interval is not None and abs(frac - 0.5) < 1e-4:
        kind, c1, r1, s1, c2, r2, s2, lx, rx = best_interval
        if kind == "bisect":
            x_dec = solve_derivative_zero_decimal(c1, r1, c2, r2, lx, rx)
        else:
            x_dec = Decimal(lx)
        dist_dec = exact_decimal_distance(river_width, c1, r1, s1, c2, r2, s2, x_dec)
        return str(dist_dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    dist_dec = Decimal(f"{best_dist:.12f}")
    return str(dist_dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def brute_golden_case(river_width, north_orient, north_radii, south_orient, south_radii):
    def build_segs(orient, radii):
        sign = 1.0 if orient == "N" else -1.0
        if orient == "S":
            sign = -1.0
        segs = []
        pos = 0
        for r in radii:
            segs.append((pos, pos + 2 * r, pos + r, r, sign))
            pos += 2 * r
            sign = -sign
        return segs

    north_sign = 1.0 if north_orient == "N" else -1.0
    south_sign = 1.0 if south_orient == "S" else -1.0
    n_segs = []
    pos = 0
    s = north_sign
    for r in north_radii:
        n_segs.append((pos, pos + 2 * r, pos + r, r, s))
        pos += 2 * r
        s = -s
    s_segs = []
    pos = 0
    s = south_sign
    for r in south_radii:
        s_segs.append((pos, pos + 2 * r, pos + r, r, s))
        pos += 2 * r
        s = -s
    best = float(river_width)
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    for nl, nr, nc, nrad, ns in n_segs:
        for sl, sr, sc, srad, ss in s_segs:
            lx = max(nl, sl)
            rx = min(nr, sr)
            if lx >= rx:
                continue
            def val(x):
                return (
                    float(river_width)
                    + shore_height_float(nc, nrad, ns, x)
                    + shore_height_float(sc, srad, ss, x)
                )
            steps = 200
            best_x = float(lx)
            best_v = val(best_x)
            for k in range(1, steps + 1):
                x = lx + (rx - lx) * k / steps
                v = val(x)
                if v < best_v:
                    best_v = v
                    best_x = x
            lo = max(float(lx), best_x - (rx - lx) / steps)
            hi = min(float(rx), best_x + (rx - lx) / steps)
            for _ in range(70):
                m1 = hi - phi * (hi - lo)
                m2 = lo + phi * (hi - lo)
                if val(m1) < val(m2):
                    hi = m2
                else:
                    lo = m1
            v = val(0.5 * (lo + hi))
            if v < best:
                best = v
    return str(Decimal(f"{best:.12f}").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def oracle(text):
    cases = parse_cases(text)
    if not cases:
        return ""
    return "\n".join(oracle_case(*case) for case in cases) + "\n"


def format_case(river_width, north_orient, north_radii, south_orient, south_radii):
    assert 3 <= river_width <= 10000, f"bad width {river_width}"
    assert 1 <= len(north_radii) <= 1000, f"bad north count {len(north_radii)}"
    assert 1 <= len(south_radii) <= 1000, f"bad south count {len(south_radii)}"
    assert sum(north_radii) == sum(south_radii), f"unaligned {sum(north_radii)} != {sum(south_radii)}"
    for radius in north_radii:
        assert 1 <= radius and radius * 2 < river_width, f"bad north radius {radius} for {river_width}"
    for radius in south_radii:
        assert 1 <= radius and radius * 2 < river_width, f"bad south radius {radius} for {river_width}"
    n_line = f"{len(north_radii)} {north_orient} " + " ".join(str(x) for x in north_radii)
    s_line = f"{len(south_radii)} {south_orient} " + " ".join(str(x) for x in south_radii)
    return f"{river_width}\n{n_line}\n{s_line}"


def format_suite(cases, sep="\n", terminator="-1", trailing="\n"):
    if not cases:
        return terminator + trailing
    return sep.join(format_case(*case) for case in cases) + sep + terminator + trailing


def random_partition(rng, total, max_r, max_count):
    radii = []
    rem = total
    while rem > 0 and len(radii) < max_count - 1:
        hi = min(max_r, rem)
        lo = max(1, (rem + (max_count - len(radii)) - 1) // (max_count - len(radii)))
        if lo > hi:
            lo = 1
        r = rng.randint(lo, hi)
        radii.append(r)
        rem -= r
    if rem > 0:
        while rem > max_r:
            radii.append(max_r)
            rem -= max_r
        if rem > 0:
            radii.append(rem)
    return radii


def make_random_block(rng, count):
    cases = []
    for idx in range(count):
        if idx < count // 4:
            river_width = rng.randint(3, 20)
            total = rng.randint(1, 20)
            max_c = 10
        elif idx < count // 2:
            river_width = rng.randint(3, 500)
            total = rng.randint(5, 300)
            max_c = 12
        else:
            river_width = rng.randint(3, 10000)
            max_r_cap = (river_width - 1) // 2
            total = rng.randint(max(1, max_r_cap // 2), min(max_r_cap * 6, 40000))
            max_c = 14
        max_r = (river_width - 1) // 2
        n_rad = random_partition(rng, total, max_r, max_c)
        s_rad = random_partition(rng, total, max_r, max_c)
        n_ori = rng.choice(("N", "S"))
        s_ori = rng.choice(("N", "S"))
        cases.append((river_width, n_ori, n_rad, s_ori, s_rad))
    return format_suite(cases)


def find_near_tie_pairs(limit_pairs=8):
    found = []
    for q in range(5, 500):
        target = (2 * q + 1) / 2.0
        for r1 in range(2, 120):
            for r2 in range(1, r1 + 1):
                rsum = r1 + r2
                if rsum <= target:
                    continue
                d_sq_ideal = rsum * rsum - (q + 0.005) ** 2
                if d_sq_ideal < 0:
                    continue
                d = int(round(math.sqrt(d_sq_ideal)))
                if d < 0 or d >= rsum:
                    continue
                s = rsum * rsum - d * d
                val = 200.0 * math.sqrt(s)
                nearest_odd = round((val - 1.0) / 2.0) * 2 + 1
                gap = abs(val - nearest_odd)
                if gap < 1e-4:
                    found.append((gap, r1, r2, d, s))
    found.sort()
    chosen = []
    seen = set()
    for item in found:
        _, r1, r2, d, s = item
        if s in seen:
            continue
        seen.add(s)
        chosen.append(item)
        if len(chosen) >= limit_pairs:
            break
    return chosen


def build_offset_case(r1, r2, diff, river_width):
    if diff == 0:
        if r1 == r2:
            return (river_width, "S", [r1], "N", [r2])
        if r1 > r2:
            pad = r1 - r2
            return (river_width, "S", [r1], "S", [pad, r2, pad])
        return build_offset_case(r2, r1, diff, river_width)
    shift = r1 + diff - r2
    n_pad_l = 0
    s_pad_l = 0
    if shift >= 0:
        if shift % 2 == 0:
            s_pad_l = shift // 2
        else:
            n_pad_l = 1
            s_pad_l = (shift + 2) // 2
    else:
        pos_shift = -shift
        if pos_shift % 2 == 0:
            n_pad_l = pos_shift // 2
        else:
            s_pad_l = 1
            n_pad_l = (pos_shift + 2) // 2
    if n_pad_l > 0:
        n_rad = [n_pad_l, r1]
        n_ori = "N"
    else:
        n_rad = [r1]
        n_ori = "S"
    if s_pad_l > 0:
        s_rad = [s_pad_l, r2]
        s_ori = "S"
    else:
        s_rad = [r2]
        s_ori = "N"
    n_sum = sum(n_rad)
    s_sum = sum(s_rad)
    if n_sum < s_sum:
        n_rad.append(s_sum - n_sum)
    elif s_sum < n_sum:
        s_rad.append(n_sum - s_sum)
    max_r = max(max(n_rad), max(s_rad))
    if max_r * 2 >= river_width:
        river_width = min(10000, max_r * 2 + 1)
    return (river_width, n_ori, n_rad, s_ori, s_rad)


def build_max_input_case(seed_val):
    rng = random.Random(seed_val)
    river_width = 10000
    n_rad = [4999 - (k % 3) for k in range(1000)]
    total = sum(n_rad)
    s_rad = [4999 - ((k + 1) % 3) for k in range(999)]
    rem = total - sum(s_rad)
    if 1 <= rem <= 4999:
        s_rad.append(rem)
    else:
        n_rad[-1] += rem - 4000
        s_rad.append(4000)
        if n_rad[-1] > 4999:
            diff = n_rad[-1] - 4999
            n_rad[-1] = 4999
            n_rad[-2] -= diff
            s_rad[-1] -= diff
    if sum(n_rad) != sum(s_rad):
        delta = sum(n_rad) - sum(s_rad)
        s_rad[0] += delta
    n_ori = "S" if rng.random() < 0.5 else "N"
    s_ori = "N" if rng.random() < 0.5 else "S"
    return (river_width, n_ori, n_rad, s_ori, s_rad)


def build_balanced_max_radii(base_shift, count=1000, max_r=4999):
    n_rad = []
    s_rad = []
    for k in range(count):
        n_rad.append(max_r - ((k + base_shift) % 50))
        s_rad.append(max_r - ((k + base_shift + 7) % 50))
    diff = sum(n_rad) - sum(s_rad)
    idx = 0
    while diff > 0:
        can = max_r - s_rad[idx % count]
        if can > 0:
            step = min(diff, can)
            s_rad[idx % count] += step
            diff -= step
        else:
            can_n = n_rad[idx % count] - 1
            step = min(diff, can_n)
            n_rad[idx % count] -= step
            diff -= step
        idx += 1
    while diff < 0:
        need = -diff
        can = max_r - n_rad[idx % count]
        if can > 0:
            step = min(need, can)
            n_rad[idx % count] += step
            diff += step
        else:
            can_s = s_rad[idx % count] - 1
            step = min(need, can_s)
            s_rad[idx % count] -= step
            diff += step
        idx += 1
    return n_rad, s_rad


def verify_oracle_asserts():
    assert oracle(SAMPLE) == "1.54\n3.00\n1.00\n"
    assert oracle_case(10, "S", [4], "N", [4]) == "2.00"
    assert oracle_case(10, "S", [3, 2], "N", [2, 3]) == "5.10"
    assert oracle_case(10, "N", [4], "S", [4]) == "10.00"
    assert oracle_case(10, "S", [3, 2], "N", [2, 3]) == brute_golden_case(10, "S", [3, 2], "N", [2, 3])
    assert oracle_case(5, "N", [1, 2, 1], "S", [2, 2]) == brute_golden_case(5, "N", [1, 2, 1], "S", [2, 2])


def build_suite():
    verify_oracle_asserts()
    suite = Suite(
        "FBRIDGES",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1_000_000,
        max_output_bytes=100_000,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "all_single_orientations", format_suite([
        (3, "N", [1], "S", [1]),
        (3, "S", [1], "N", [1]),
        (3, "N", [1], "N", [1]),
        (3, "S", [1], "S", [1]),
        (4, "S", [1], "N", [1]),
        (5, "S", [2], "N", [2]),
        (5, "N", [2], "S", [2]),
        (5, "S", [1, 1], "N", [2]),
        (5, "S", [2], "N", [1, 1]),
    ]))
    suite.add("02_tiny", "minimal_single_case", format_suite([
        (3, "S", [1], "N", [1]),
    ]))
    suite.add("02_tiny", "minimal_retreating", format_suite([
        (3, "N", [1], "S", [1]),
    ]))
    suite.add("02_tiny", "tiny_equal_pair_w4", format_suite([
        (4, "S", [1], "N", [1]),
    ]))
    suite.add("02_tiny", "tiny_two_vs_one_w5", format_suite([
        (5, "S", [1, 1], "N", [2]),
    ]))

    max_n_same = [4999] * 1000
    suite.add("03_boundary", "min_and_max_scalar_edges", format_suite([
        (3, "S", [1], "N", [1]),
        (9999, "S", [4999], "N", [4999]),
        (10000, "S", [4999], "N", [4999]),
        (10000, "N", [4999], "S", [4999]),
        (10000, "S", [4999], "S", [4999]),
        (10000, "N", [4999], "N", [4999]),
        (10000, "S", [1], "N", [1]),
        (10000, "S", [1000], "N", [1] * 1000),
        (10000, "S", [1] * 1000, "N", [1000]),
        (10000, "S", [4999] * 1000, "N", [4999] * 1000),
        (10000, "N", [4999] * 1000, "S", [4999] * 1000),
        (10000, "S", max_n_same, "N", [4999] * 1000),
    ]))
    suite.add("03_boundary", "odd_width_max_radii", format_suite([
        (9999, "S", [4999, 1], "N", [1, 4999]),
        (9999, "S", [4998, 2], "N", [4999, 1]),
        (10000, "S", [4999, 4999], "S", [4999, 4999]),
        (10000, "N", [4999, 4999], "N", [4999, 4999]),
        (10000, "S", [1] * 1000, "S", [1] * 1000),
    ]))
    suite.add("03_boundary", "asymmetric_counts_max", format_suite([
        (10000, "S", [1000], "S", [1] * 1000),
        (10000, "N", [1000], "N", [1] * 1000),
        (10000, "S", [1] * 1000, "S", [1000]),
        (10000, "N", [1] * 1000, "N", [1000]),
    ]))

    inc_r = list(range(1, 51))
    dec_r = list(range(50, 0, -1))
    pal_r = list(range(1, 26)) + list(range(25, 0, -1))
    alt_r = [1 if k % 2 == 0 else 49 for k in range(100)]
    suite.add("04_structured", "patterns_equal_mono_pal_alt", format_suite([
        (101, "S", [10] * 20, "N", [10] * 20),
        (101, "S", [10] * 20, "S", [10] * 20),
        (101, "S", inc_r, "N", dec_r),
        (101, "S", inc_r, "S", inc_r),
        (101, "S", pal_r, "N", pal_r),
        (101, "S", alt_r, "N", list(reversed(alt_r))),
        (101, "S", [1] + [10] * 18 + [1], "N", [10] * 18 + [2]),
        (101, "N", [5] * 30, "S", [3] * 50),
    ]))
    suite.add("04_structured", "phase_shifted_uniform", format_suite([
        (25, "S", [5] * 10, "N", [1] + [5] * 9 + [4]),
        (25, "S", [5] * 10, "N", [2] + [5] * 9 + [3]),
        (25, "S", [5] * 10, "N", [3] + [5] * 9 + [2]),
        (25, "S", [5] * 10, "N", [4] + [5] * 9 + [1]),
        (25, "S", [5] * 10, "N", [5] * 10),
    ]))
    suite.add("04_structured", "mirror_image_shores", format_suite([
        (101, "S", [1, 3, 7, 15, 31], "N", [31, 15, 7, 3, 1]),
        (101, "S", [1, 3, 7, 15, 31], "S", [31, 15, 7, 3, 1]),
    ]))

    comb_n = [1] + [2] * 999
    comb_s = [2] * 999 + [1]
    hide_n = [1] * 999 + [4999]
    hide_s = [1] * 999 + [4999]
    touch_n = [10, 10, 10]
    touch_s = [10, 10, 10]
    suite.add("05_adversarial", "comb_hidden_and_touching", format_suite([
        (10000, "S", comb_n, "N", comb_s),
        (10000, "N", comb_n, "S", comb_s),
        (10000, "N", hide_n, "S", hide_s),
        (10000, "S", [1000], "N", [1] * 1000),
        (10000, "S", [1] * 1000, "N", [1000]),
        (10000, "S", touch_n, "S", touch_s),
        (10000, "S", [4999, 1], "S", [4999, 1]),
        (10000, "N", [4999, 1], "N", [4999, 1]),
        (10000, "S", [1, 4999], "N", [4999, 1]),
        (10000, "S", [4999, 1, 1], "N", [1, 1, 4999]),
    ]))
    suite.add("05_adversarial", "nested_small_in_huge_bay", format_suite([
        (10000, "S", [1, 1, 200, 1, 1], "S", [102, 102]),
        (10000, "S", [2, 1, 1, 2], "S", [6]),
        (10000, "N", [6], "N", [2, 1, 1, 2]),
        (10000, "S", [500, 1, 1, 500], "S", [1002]),
        (10000, "S", [200, 100, 200], "S", [500]),
        (10000, "S", [200, 100, 200], "N", [250, 250]),
    ]))
    suite.add("05_adversarial", "late_winner_only", format_suite([
        (10000, "N", [10] * 999 + [4999], "S", [10] * 999 + [4999]),
        (10000, "S", [10] * 998 + [1, 4999], "N", [10] * 998 + [1, 4999]),
        (10000, "N", [4999] + [1] * 999, "S", [4999] + [1] * 999),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    ex_cases = []
    for total in (1, 2, 3):
        partitions = []
        def gen_part(rem, cur):
            if rem == 0:
                partitions.append(cur)
                return
            for r in (1, 2):
                if r <= rem:
                    gen_part(rem - r, cur + [r])
        gen_part(total, [])
        for p1 in partitions:
            for p2 in partitions:
                for o1 in ("N", "S"):
                    for o2 in ("N", "S"):
                        ex_cases.append((5, o1, p1, o2, p2))
    suite.add("07_exhaustive", "all_pairs_total_le_3_w5", format_suite(ex_cases))

    ex_w3 = []
    for o1 in ("N", "S"):
        for o2 in ("N", "S"):
            for k in (1, 2, 3):
                ex_w3.append((3, o1, [1] * k, o2, [1] * k))
    suite.add("07_exhaustive", "all_unit_pairs_w3", format_suite(ex_w3))

    max_in_cases = []
    for k in range(100):
        n_rad, s_rad = build_balanced_max_radii(k)
        n_ori = "S" if k % 2 == 0 else "N"
        s_ori = "N" if k % 3 == 0 else "S"
        max_in_cases.append((10000, n_ori, n_rad, s_ori, s_rad))
    suite.add("08_max_input", "hundred_max_1000_shore_cases", format_suite(max_in_cases))

    max_out_cases = []
    for k in range(20000):
        rw = 3 + (k % 7)
        o1 = "S" if k % 2 == 0 else "N"
        o2 = "N" if k % 3 == 0 else "S"
        max_out_cases.append((rw, o1, [1], o2, [1]))
    suite.add("09_max_output", "twenty_thousand_tiny_cases", format_suite(max_out_cases))

    fmt_text = (
        "\n\n  5  \n   3   N   1   2   1   \n  2  S  2  2  \n\n"
        "  3\r\n1\tN\t1\r\n1\tS\t1\r\n\r\n"
        "  3  \n  1 S 1  \n  1 N 1  \n\n\n"
        "  10  \n  2 S 3 2  \n  2 N 2 3  \n  -1  \n"
    )
    suite.add("10_format", "blanks_spaces_tabs_crlf", fmt_text, raw=True)

    suite.add("11_state", "alternating_extreme_and_tiny", format_suite([
        (10000, "S", [4999] * 1000, "N", [4999] * 1000),
        (3, "N", [1], "S", [1]),
        (10000, "N", [4999] * 1000, "S", [4999] * 1000),
        (3, "S", [1], "N", [1]),
        (5, "N", [1, 2, 1], "S", [2, 2]),
        (5, "N", [1, 2, 1], "S", [2, 2]),
        (10000, "S", [4999], "N", [4999]),
        (10000, "S", [1], "N", [1]),
        (10000, "S", [4999] * 500, "S", [4999] * 500),
        (3, "S", [1], "N", [1]),
    ]))

    suite.add("12_numeric", "int64_bounds_and_max_squares", format_suite([
        (10000, "S", [4999], "N", [4999]),
        (9999, "S", [4999], "N", [4999]),
        (10000, "S", [4999, 4998], "N", [4998, 4999]),
        (10000, "S", [4999] * 1000, "N", [4999] * 1000),
        (10000, "S", [4999] * 999 + [4998], "N", [4998] + [4999] * 999),
        (10000, "N", [4999] * 1000, "S", [4999] * 1000),
        (10000, "S", [4999, 4999], "N", [1, 4998, 4998, 1]),
        (10000, "S", [1, 4999, 4999, 1], "N", [4999, 1, 1, 4999]),
        (10000, "S", [4999] * 1000, "S", [4999] * 1000),
        (10000, "N", [4999] * 1000, "N", [4999] * 1000),
    ]))

    long_cases = []
    for k in range(80):
        n_rad = [4000] + [4001 - (j % 2) for j in range(999)]
        s_rad = [4001 - ((j + 1) % 2) for j in range(999)] + [4000]
        if sum(n_rad) != sum(s_rad):
            delta = sum(n_rad) - sum(s_rad)
            s_rad[0] += delta
        long_cases.append((10000, "S", n_rad, "N", s_rad))
    suite.add("13_long_run", "eighty_interleaved_1000_combs", format_suite(long_cases))

    extreme_cases = []
    for k in range(95):
        n_rad, s_rad = build_balanced_max_radii(k * 3)
        if k % 2 == 0:
            diff_n = 4999 - n_rad[-1]
            diff_s = 4999 - s_rad[-1]
            n_rad[-1] = 4999
            s_rad[-1] = 4999
            n_rad[0] -= diff_n
            s_rad[0] -= diff_s
        extreme_cases.append((10000, "S", n_rad, "N", s_rad))
    suite.add("14_extreme", "combined_max_width_count_radius", format_suite(extreme_cases))

    env_text = (
        "\r\n\t \t\r\n"
        "00005\r\n"
        "003\tN\t001\t002\t001   \r\n"
        "002   S   0002   0002\t\r\n"
        "   \t   \r\n"
        "0010000\n"
        "0001\tS\t004999\t\n"
        "0001\tN\t004999\t\n"
        "   \n"
        "0003\n001 S 001\n001 N 001\n"
        "-001"
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros_crlf_tabs", env_text, raw=True)

    suite.skip(
        "16_recursion",
        "The problem uses collinear shore intervals solved by an iterative two-pointer sweep with no recursion, trees, or graphs.",
    )

    mem_n = [4999] * 1000
    mem_s = [4999] * 1000
    suite.add("17_memory", "max_arrays_and_large_buffer", format_suite([
        (10000, "S", mem_n, "N", mem_s),
        (10000, "S", [1000], "N", [1] * 1000),
        (10000, "S", [1] * 1000, "N", [1000]),
        (10000, "S", [4999] * 999 + [1], "N", [1] + [4999] * 999),
        (10000, "S", [4500] * 1000, "N", [4500] * 1000),
        (10000, "N", [4999] * 1000, "S", [4999] * 1000),
    ] * 10))

    near_ties = find_near_tie_pairs(12)
    prec_cases = [
        (10, "S", [4], "N", [4]),
        (10, "S", [3, 2], "N", [2, 3]),
        (13, "S", [3, 2], "N", [2, 3]),
        (100, "S", [3, 1], "N", [4]),
        (10000, "S", [4999], "N", [4999]),
        (10000, "S", [4000, 999], "N", [999, 4000]),
        (10000, "S", [1200, 1200], "N", [1200, 1200]),
        (10000, "N", [1], "S", [1]),
        (11, "S", [5], "N", [5]),
    ]
    for _, r1, r2, diff, _ in near_ties:
        rw = max(r1, r2) * 2 + 5
        prec_cases.append(build_offset_case(r1, r2, diff, rw))
    suite.add("18_precision", "near_half_cent_and_exact_squares", format_suite(prec_cases))
    suite.add("18_precision", "exact_pythagorean_distances", format_suite([
        (10, "S", [3, 1], "N", [4]),
        (10, "S", [5 - 1], "N", [4]),
        (25, "S", [6, 4], "N", [2, 8]),
        (25, "S", [9, 3], "N", [3, 9]),
        (100, "S", [20, 5], "N", [5, 20]),
        (100, "S", [30, 10], "N", [10, 30]),
    ]))
    suite.add("18_precision", "tiny_fractional_formatting", format_suite([
        (3, "S", [1], "N", [1]),
        (11, "S", [3, 2], "N", [2, 3]),
        (7, "S", [2, 1], "N", [1, 2]),
        (9, "S", [3, 1], "N", [2, 2]),
        (13, "S", [4, 2], "N", [3, 3]),
    ]))

    suite.skip(
        "19_collision",
        "The problem processes ordered collinear semicircle intervals on two shores and uses no hashing, maps, or deduplication.",
    )

    trap_cases = [
        (10, "N", [1, 3, 1], "S", [2, 3]),
        (20, "S", [2, 7], "N", [7, 2]),
        (20, "S", [7, 2], "N", [2, 7]),
        (20, "S", [8, 1], "N", [1, 8]),
        (100, "N", [40, 1, 1], "S", [40, 1, 1]),
        (100, "S", [40, 1, 1], "S", [40, 1, 1]),
        (100, "S", [10, 40, 2], "N", [10, 2, 40]),
        (100, "S", [5, 10, 3], "N", [3, 10, 5]),
        (50, "N", [20, 4, 20], "S", [20, 4, 20]),
        (50, "S", [1, 20, 1], "N", [2, 18, 2]),
    ]
    suite.add("20_heuristic_trap", "breaks_endpoints_centers_midpoint_greedy", format_suite(trap_cases))
    suite.add("20_heuristic_trap", "trap_midpoint_not_weighted", format_suite([
        (200, "S", [90, 10], "N", [20, 80]),
        (200, "S", [80, 20], "N", [10, 90]),
        (200, "S", [70, 5], "N", [15, 60]),
    ]))
    suite.add("20_heuristic_trap", "trap_largest_pair_retreating", format_suite([
        (200, "N", [90, 15, 90], "S", [90, 15, 90]),
        (200, "N", [95, 2, 2, 95], "S", [95, 2, 2, 95]),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
