#!/usr/bin/env python3
from fractions import Fraction
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_COORD = 100000
MAX_N = 1000
MAX_INPUT_BYTES = 400000
MAX_OUTPUT_BYTES = 140000

SAMPLE_TEXT = """4
4 5 1
2 4 2
3 5 3
3 7 2
1
1 2 1
2
10 20 20
20 40 10
2
15 25 20
20 40 10
7
99998 99999 25000
99998 100000 50000
99996 100000 100000
1 3 100000
2 5 100000
1 5 60000
1 99999 100000
5
2 3 10
4 5 6
6 8 11
12 14 3
1 13 2
-1
"""

SAMPLE_EXPECTED = """6.90
0.50
200.00
190.00
5000331093.88
28.91
"""


def parse_cases(text):
    tokens = text.split()
    pos = 0
    cases = []
    while pos < len(tokens):
        n = int(tokens[pos])
        pos += 1
        if n < 0:
            break
        tris = []
        for _ in range(n):
            left_x = int(tokens[pos])
            right_x = int(tokens[pos + 1])
            height = int(tokens[pos + 2])
            pos += 3
            tris.append((left_x, right_x, height))
        cases.append(tris)
    return cases


def format_cases(cases, sep="\n", eof_newline=True):
    lines = []
    for tris in cases:
        lines.append(str(len(tris)))
        for left_x, right_x, height in tris:
            lines.append(f"{left_x} {right_x} {height}")
    lines.append("-1")
    text = sep.join(lines)
    if eof_newline:
        text += "\n"
    return text


def format_half_up_cents(total_num, total_den):
    q, r = divmod(total_num, total_den)
    if r * 2 >= total_den:
        q += 1
    whole, cents = divmod(q, 100)
    return f"{whole}.{cents:02d}"


def brute_fraction_area(tris):
    segs = []
    xs = set()
    for left_x, right_x, height in tris:
        mid_x = Fraction(left_x + right_x, 2)
        fl = Fraction(left_x)
        fr = Fraction(right_x)
        xs.add(fl)
        xs.add(mid_x)
        xs.add(fr)
        slope = Fraction(2 * height, right_x - left_x)
        segs.append((fl, mid_x, slope, -slope * fl))
        segs.append((mid_x, fr, -slope, slope * fr))
    count = len(segs)
    for i in range(count):
        l1, r1, a1, b1 = segs[i]
        for j in range(i + 1, count):
            l2, r2, a2, b2 = segs[j]
            lo = max(l1, l2)
            hi = min(r1, r2)
            if lo < hi and a1 != a2:
                cross = (b2 - b1) / (a1 - a2)
                if lo < cross < hi:
                    xs.add(cross)
    xs = sorted(xs)
    total = Fraction(0)
    for idx in range(len(xs) - 1):
        x0 = xs[idx]
        x1 = xs[idx + 1]
        xm = (x0 + x1) / 2
        best_y = Fraction(0)
        best_line = None
        for l, r, a, b in segs:
            if l <= xm <= r:
                y = a * xm + b
                if y > best_y:
                    best_y = y
                    best_line = (a, b)
        if best_line is not None:
            a, b = best_line
            total += (a * x0 + b + a * x1 + b) * (x1 - x0) / 2
    scaled = total * 100
    return format_half_up_cents(scaled.numerator, scaled.denominator)


def sweep_exact_area(tris):
    segs = []
    for left_x, right_x, height in tris:
        span = right_x - left_x
        dl = left_x * 2
        dm = left_x + right_x
        dr = right_x * 2
        segs.append((dl, dm, height, -dl * height, span))
        segs.append((dm, dr, -height, dr * height, span))
    segs.sort(key=lambda item: item[0])
    total_segs = len(segs)
    next_idx = 0
    active = []
    cur_num = segs[0][0]
    cur_den = 1
    total_int = 0
    area_num = 0
    area_den = 1
    pieces = []

    while active or next_idx < total_segs:
        if not active:
            cur_num = segs[next_idx][0]
            cur_den = 1
        while next_idx < total_segs and segs[next_idx][0] * cur_den <= cur_num:
            active.append(segs[next_idx])
            next_idx += 1
        kept = []
        for seg in active:
            if seg[1] * cur_den > cur_num:
                kept.append(seg)
        active = kept
        if not active:
            continue

        best = active[0]
        bp, bq, bd = best[2], best[3], best[4]
        by_num = bp * cur_num + bq * cur_den
        for seg in active[1:]:
            sp, sq, sd = seg[2], seg[3], seg[4]
            sy_num = sp * cur_num + sq * cur_den
            lhs = sy_num * bd
            rhs = by_num * sd
            take = False
            if lhs > rhs:
                take = True
            elif lhs == rhs:
                slhs = sp * bd
                srhs = bp * sd
                if slhs > srhs:
                    take = True
                elif slhs == srhs and seg[1] > best[1]:
                    take = True
            if take:
                best = seg
                bp, bq, bd = sp, sq, sd
                by_num = sy_num

        next_num = best[1]
        next_den = 1
        if next_idx < total_segs:
            cand_num = segs[next_idx][0]
            if cand_num < next_num:
                next_num = cand_num

        for seg in active:
            if seg is best:
                continue
            sp, sq, sd = seg[2], seg[3], seg[4]
            denom = bp * sd - sp * bd
            if denom == 0:
                continue
            numer = sq * bd - bq * sd
            if denom < 0:
                denom = -denom
                numer = -numer
            if numer * cur_den <= cur_num * denom:
                continue
            if numer * next_den >= next_num * denom:
                continue
            if numer <= seg[1] * denom:
                g = math.gcd(numer, denom)
                next_num = numer // g
                next_den = denom // g

        a_val = cur_num * next_den
        b_val = next_num * cur_den
        c_val = cur_den * next_den
        sum_y_num = bp * (a_val + b_val) + 2 * bq * c_val
        dx_num = b_val - a_val
        p_num = 25 * sum_y_num * dx_num
        p_den = bd * c_val * c_val
        q_part, r_part = divmod(p_num, p_den)
        total_int += q_part
        if r_part != 0:
            g = math.gcd(r_part, p_den)
            pieces.append((r_part // g, p_den // g))

        cur_num = next_num
        cur_den = next_den

    if not pieces:
        return format_half_up_cents(total_int, 1)

    def add_pair(left_pair, right_pair):
        n1, d1 = left_pair
        n2, d2 = right_pair
        g = math.gcd(d1, d2)
        d1p = d1 // g
        d2p = d2 // g
        num = n1 * d2p + n2 * d1p
        if num == 0:
            return (0, 1)
        den = d1p * d2
        g2 = math.gcd(num, den)
        return (num // g2, den // g2)

    if len(pieces) > 120:
        scale = 1 << 160
        lo_sum = 0
        inexact = 0
        for num, den in pieces:
            q_val, rem_val = divmod(num * scale, den)
            lo_sum += q_val
            if rem_val != 0:
                inexact += 1
        half = scale >> 1
        lo_round = total_int + (lo_sum + half) // scale
        hi_round = total_int + (lo_sum + inexact + half) // scale
        if lo_round == hi_round:
            return format_half_up_cents(lo_round, 1)

    while len(pieces) > 1:
        next_level = []
        for idx in range(0, len(pieces), 2):
            if idx + 1 < len(pieces):
                next_level.append(add_pair(pieces[idx], pieces[idx + 1]))
            else:
                next_level.append(pieces[idx])
        pieces = next_level
    area_num, area_den = pieces[0]
    return format_half_up_cents(total_int * area_den + area_num, area_den)


def oracle(text):
    cases = parse_cases(text)
    out = [sweep_exact_area(tris) for tris in cases]
    return "\n".join(out) + "\n"


def verify_oracle():
    assert oracle(SAMPLE_TEXT) == SAMPLE_EXPECTED
    for tris in parse_cases(SAMPLE_TEXT):
        assert sweep_exact_area(tris) == brute_fraction_area(tris)
    assert sweep_exact_area([(1, 101, 199), (100, 200, 199)]) == "19899.01"
    assert sweep_exact_area([(1, 7, 1), (5, 11, 1), (21, 27, 2), (25, 31, 2), (101, 201, 1), (200, 300, 1)]) == "117.00"
    rng = random.Random(201208)
    for _ in range(20):
        seen = set()
        tris = []
        target = rng.randint(2, 18)
        while len(tris) < target:
            l = rng.randint(1, 25)
            r = rng.randint(l + 1, 30)
            h = rng.randint(1, 20)
            if (l, r, h) not in seen:
                seen.add((l, r, h))
                tris.append((l, r, h))
        assert sweep_exact_area(tris) == brute_fraction_area(tris)


def unique_tris(candidates):
    seen = set()
    out = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def make_random_case(rng, count, coord_hi=MAX_COORD, height_hi=MAX_COORD):
    seen = set()
    tris = []
    while len(tris) < count:
        left_x = rng.randint(1, coord_hi - 1)
        right_x = rng.randint(left_x + 1, coord_hi)
        height = rng.randint(1, height_hi)
        key = (left_x, right_x, height)
        if key not in seen:
            seen.add(key)
            tris.append(key)
    return tris


def make_sawtooth(count, base_start=1, span=100, step=10, height=MAX_COORD):
    return [(base_start + i * step, base_start + i * step + span, height) for i in range(count)]


def make_crossing_fan(half, start_x=1):
    tris = []
    for i in range(half):
        l = start_x + i * 20
        r = l + 10
        h = MAX_COORD - i * 50
        tris.append((l, r, h))
    for i in range(half):
        l = start_x + i
        r = min(MAX_COORD, l + 50000 + i * 5)
        h = 30000 + i * 100
        tris.append((l, r, h))
    return unique_tris(tris)


def make_nested_apex_poke(count):
    tris = []
    mid = 50000
    for i in range(count):
        half = 1 + i * 40
        h = 1000 + i * 95
        tris.append((mid - half, mid + half, h))
    return tris


def make_almost_collinear(count):
    tris = []
    for i in range(count):
        span = 1000 + i
        h = 50000 + (i % 7) - 3
        tris.append((1 + i * 2, 1 + i * 2 + span, h))
    return tris


def make_high_digits_case(seed, count=MAX_N):
    rng = random.Random(seed)
    seen = set()
    tris = []
    while len(tris) < count:
        left_x = rng.randint(10000, 89999)
        right_x = rng.randint(left_x + 1000, 99999)
        height = rng.randint(10000, 99999)
        key = (left_x, right_x, height)
        if key not in seen:
            seen.add(key)
            tris.append(key)
    return tris


def main():
    verify_oracle()
    suite = Suite(
        "TAP2012H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "sample", SAMPLE_TEXT, expected=SAMPLE_EXPECTED)

    suite.add("02_tiny", "single_min", format_cases([[(1, 2, 1)]]))
    suite.add("02_tiny", "two_disjoint", format_cases([[(1, 2, 1), (3, 4, 1)]]))
    suite.add("02_tiny", "two_touch", format_cases([[(1, 2, 1), (2, 3, 1)]]))
    suite.add("02_tiny", "same_base_diff_h", format_cases([[(1, 2, 1), (1, 2, 2), (1, 2, 3)]]))
    suite.add("02_tiny", "narrow_tall", format_cases([[(1, 2, 100000), (2, 3, 99999)]]))

    suite.add("03_boundary", "extremes", format_cases([
        [(1, 2, 1)],
        [(1, MAX_COORD, MAX_COORD)],
        [(MAX_COORD - 1, MAX_COORD, MAX_COORD)],
        [(MAX_COORD - 1, MAX_COORD, 1)],
        [(1, MAX_COORD, 1)],
        [(1, 3, MAX_COORD), (MAX_COORD - 2, MAX_COORD, MAX_COORD)],
        [(1, 2, 1), (1, 3, 1), (1, 4, 1), (99997, 100000, 1), (99998, 100000, 1), (99999, 100000, 1)],
    ]))
    suite.add("03_boundary", "max_n_single", format_cases([make_sawtooth(MAX_N, 1, 200, 90, 99999)]))

    suite.add("04_structured", "sorted_and_reverse", format_cases([
        [(i * 10 + 1, i * 10 + 20, i + 1) for i in range(120)],
        [(1200 - i * 10, 1220 - i * 10, 120 - i) for i in range(120)],
    ]))
    suite.add("04_structured", "fans_and_concentric", format_cases([
        [(1, 2 + i * 20, 1000 + i * 10) for i in range(150)],
        [(MAX_COORD - 2 - i * 20, MAX_COORD, 1000 + i * 10) for i in range(150)],
        [(50000 - i * 50, 50000 + i * 50, 100 + i * 20) for i in range(1, 151)],
    ]))
    suite.add("04_structured", "collinear_and_equal_h", format_cases([
        [(1, 1 + 2 * i, i) for i in range(1, 101)],
        [(10000 - 2 * i, 10000, i) for i in range(1, 101)],
        [(1 + i * 3, 1 + i * 3 + 10, 50) for i in range(200)],
        [(1 + i * 4, 5 + i * 4, 1 + (i % 2) * 99999) for i in range(200)],
    ]))
    suite.add("04_structured", "identical_slopes_shift", format_cases([
        [(1 + i * 5, 1 + i * 5 + 100, 50) for i in range(200)],
        [(1 + i * 5, 1 + i * 5 + 100, 100) for i in range(200)],
    ]))

    suite.add("05_adversarial", "sawtooth_1000", format_cases([make_sawtooth(MAX_N, 1, 1000, 90, MAX_COORD)]))
    suite.add("05_adversarial", "crossing_fan_1000", format_cases([make_crossing_fan(500, 1)]))
    suite.add("05_adversarial", "nested_poke_1000", format_cases([make_nested_apex_poke(MAX_N)]))
    suite.add("05_adversarial", "almost_collinear_1000", format_cases([make_almost_collinear(MAX_N)]))
    suite.add("05_adversarial", "spike_through_wide", format_cases([
        [(1, MAX_COORD, 40000)] + [(10 + i * 90, 12 + i * 90, 40000 + (i % 5) * 10000) for i in range(MAX_N - 1)]
    ]))

    for seed_idx in range(32):
        rng = random.Random(1000 + seed_idx)
        if seed_idx < 8:
            tris = make_random_case(rng, 200, 100, 100)
        elif seed_idx < 16:
            tris = make_random_case(rng, 200, 5000, 10000)
        else:
            tris = make_random_case(rng, 200, MAX_COORD, MAX_COORD)
        suite.add("06_random", f"s{seed_idx:02d}", format_cases([tris]), seed=str(1000 + seed_idx))

    all_small = [(l, r, h) for l in range(1, 5) for r in range(l + 1, 5) for h in range(1, 3)]
    pair_cases = []
    for i in range(len(all_small)):
        for j in range(i + 1, len(all_small)):
            pair_cases.append([all_small[i], all_small[j]])
    suite.add("07_exhaustive", "all_small_pairs", format_cases(pair_cases))

    max_in_cases = [make_high_digits_case(5000 + k, MAX_N) for k in range(21)]
    suite.add("08_max_input", "twentyone_full", format_cases(max_in_cases))

    max_out_cases = []
    for k in range(10000):
        offset = k % 50
        max_out_cases.append([(1 + offset, MAX_COORD - offset, MAX_COORD - (k % 200))])
    suite.add("09_max_output", "tenk_max_area", format_cases(max_out_cases))

    suite.add("10_format", "blanks_spaces_crlf", (
        "\r\n  4   \r\n"
        "  4   5   1  \r\n"
        "2  4  2\r\n\r\n"
        "3 5 3\r\n"
        "3   7   2   \r\n\r\n"
        "1\r\n"
        "1 2 1\r\n\r\n"
        "  -1  \r\n"
    ), raw=True, expected="6.90\n0.50\n")

    rep_case = [(1, 101, 199), (100, 200, 199)]
    suite.add("11_state", "mixed_sizes_and_repeats", format_cases([
        rep_case,
        rep_case,
        make_sawtooth(400, 1, 200, 50, 10000),
        [(1, 2, 1)],
        rep_case,
        make_nested_apex_poke(300),
        [(10, 20, 20), (20, 40, 10)],
        rep_case,
    ]))

    suite.add("12_numeric", "max_area_and_slopes", format_cases([
        [(1, MAX_COORD, MAX_COORD), (1, MAX_COORD - 1, MAX_COORD), (2, MAX_COORD, MAX_COORD)],
        [(1, 2, MAX_COORD), (1, MAX_COORD, 1)],
        [(1, 3, MAX_COORD), (2, MAX_COORD, MAX_COORD - 1), (1, 100000, 99999)],
        [(1, 99999, 100000), (2, 100000, 100000), (1, 100000, 1)],
        [(99998, 100000, 100000), (1, 100000, 100000), (1, 99999, 99999)],
    ]))

    long_cases = [
        make_crossing_fan(500, 100),
        make_sawtooth(MAX_N, 50, 2000, 95, 99999),
        make_almost_collinear(MAX_N),
        make_high_digits_case(9001, MAX_N),
        make_high_digits_case(9002, MAX_N),
    ]
    suite.add("13_long_run", "five_heavy_1000", format_cases(long_cases))

    extreme_cases = [
        make_high_digits_case(9991, MAX_N),
        [(1, MAX_COORD, MAX_COORD)] + [(1 + i * 95, 1 + i * 95 + 1000, MAX_COORD - i) for i in range(MAX_N - 1)],
        [(1, MAX_COORD, MAX_COORD)] + [(1 + i * 2, MAX_COORD - i * 2, MAX_COORD - i * 10) for i in range(1, 500)] + [(5000 + i * 50, 5000 + i * 50 + 2000, MAX_COORD) for i in range(500)],
    ]
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    suite.add("15_envelope", "no_eof_nl_zeros_tabs", (
        "  \t0004\t\r\n"
        "0004\t0005\t0001\r\n"
        "\t0002   0004\t0002  \r\n"
        "0003\t0005\t0003\r\n"
        "0003 0007 0002\r\n"
        "   \t  \r\n"
        "0001\r\n"
        "00001\t00002\t00001\r\n"
        "\t-1"
    ), raw=True, expected="6.90\n0.50\n")

    suite.add("16_recursion", "full_depth_1000", format_cases([make_sawtooth(MAX_N, 1, 500, 99, 80000)]))

    suite.add("17_memory", "max_envelope_switches", format_cases([
        [(1, MAX_COORD, 10000)] + [(10 + i * 90, 12 + i * 90, 90000) for i in range(MAX_N - 1)],
        make_crossing_fan(500, 500),
    ]))

    suite.add("18_precision", "exact_ties_and_carries", format_cases([
        [(1, 101, 199), (100, 200, 199)],
        [(1, 101, 1), (100, 200, 1)],
        [(1, 7, 1), (5, 11, 1), (21, 27, 2), (25, 31, 2), (101, 201, 1), (200, 300, 1)],
        [(1, 7, 1), (5, 11, 1), (21, 27, 2), (25, 31, 2), (101, 201, 199), (200, 300, 199)],
        [(1, 3, 1), (2, 4, 3)],
        [(1, 7, 1), (4, 10, 19)],
        [(1000, 100000, 100000), (1, 101, 199), (100, 200, 199)],
        [(1000, 100000, 100000), (1, 7, 1), (5, 11, 1), (21, 27, 2), (25, 31, 2), (101, 201, 199), (200, 300, 199)],
        [(1, 99999, 100000), (1, 100000, 100000), (2, 100000, 99999)],
        [(1, 101, 199), (100, 200, 199)] + [(1000 + i * 20, 1010 + i * 20, 2 * (i + 1)) for i in range(998)],
    ]))

    suite.skip(
        "19_collision",
        "no hash container is used; coordinates and segments live in flat arrays merged by index",
    )

    suite.add("20_heuristic_trap", "greedy_and_collinear_traps", format_cases([
        [(1, 101, 10), (50, 52, 100)],
        [(1, 5, 4), (1, 3, 2), (2, 6, 4)],
        [(1, 11, 10), (2, 12, 10), (5, 7, 9)],
        [(1, 100, 50), (49, 52, 51)],
        [(1, 10, 10), (5, 14, 10), (6, 13, 10)],
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"classes={len(report['classes'])}, skips={len(report['skips'])}, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
