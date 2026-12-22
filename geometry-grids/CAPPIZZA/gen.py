#!/usr/bin/env python3
import decimal
import math
import pathlib
import sys
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

decimal.getcontext().prec = 50


def parse_normalized_pair(x_tok, y_tok):
    xd = decimal.Decimal(x_tok)
    yd = decimal.Decimal(y_tok)
    if xd == 0 and yd == 0:
        return (0.0, 0.0)
    if xd == 0:
        return (0.0, 1.0 if yd > 0 else -1.0)
    if yd == 0:
        return (1.0 if xd > 0 else -1.0, 0.0)
    shift = max(xd.adjusted(), yd.adjusted())
    if shift > 200 or shift < -200:
        scale = decimal.Decimal(1).scaleb(-shift)
        return (float(xd * scale), float(yd * scale))
    return (float(xd), float(yd))


def cross_sign(ax, ay, bx, by):
    return ax * by - ay * bx


def solve_single_two_pointer(points):
    total = len(points)
    capers_total = sum(1 for _, _, is_caper in points if is_caper)
    peppers_total = total - capers_total
    need_c = capers_total // 2
    need_p = peppers_total // 2
    enriched = []
    for x_tok, y_tok, is_caper in points:
        xf, yf = parse_normalized_pair(x_tok, y_tok)
        angle = math.atan2(yf, xf)
        if angle < 0.0:
            angle += 2.0 * math.pi
        enriched.append((angle, xf, yf, 1 if is_caper else 0))
    enriched.sort(key=lambda item: item[0])
    ring = enriched + [(a + 2.0 * math.pi, xf, yf, kind) for a, xf, yf, kind in enriched]
    right = 0
    cap_in = 0
    pep_in = 0
    for left in range(total):
        la, lx, ly, lkind = ring[left]
        if right <= left:
            right = left + 1
            cap_in = 0
            pep_in = 0
        while right < left + total:
            ra, rx, ry, rkind = ring[right]
            diff = ra - la
            if diff < math.pi - 1e-11:
                pass
            elif diff > math.pi + 1e-11:
                break
            else:
                if cross_sign(lx, ly, rx, ry) <= 0.0:
                    break
            if rkind == 1:
                cap_in += 1
            else:
                pep_in += 1
            right += 1
        if cap_in == need_c and pep_in == need_p:
            return "YES"
        if right > left + 1:
            if ring[left + 1][3] == 1:
                cap_in -= 1
            else:
                pep_in -= 1
    return "NO"


def solve_exact_brute(points):
    parsed = []
    total_c = 0
    total_p = 0
    for x_tok, y_tok, is_caper in points:
        parsed.append((Fraction(x_tok), Fraction(y_tok), is_caper))
        if is_caper:
            total_c += 1
        else:
            total_p += 1
    need_c = total_c // 2
    need_p = total_p // 2
    for base_x, base_y, _ in parsed:
        cap_in = 0
        pep_in = 0
        for other_x, other_y, other_c in parsed:
            if base_x * other_y - base_y * other_x > 0:
                if other_c:
                    cap_in += 1
                else:
                    pep_in += 1
        if cap_in == need_c and pep_in == need_p:
            return "YES"
    return "NO"


def assert_case_valid(pts, c_cnt, p_cnt):
    assert c_cnt >= 0 and p_cnt >= 0
    assert c_cnt % 2 == 0 and p_cnt % 2 == 0, f"odd count: c={c_cnt}, p={p_cnt}"
    assert 2 <= c_cnt + p_cnt <= 30000
    folded = []
    for x_tok, y_tok, _ in pts:
        xf, yf = parse_normalized_pair(x_tok, y_tok)
        assert not (xf == 0.0 and yf == 0.0)
        if yf < 0.0 or (yf == 0.0 and xf < 0.0):
            xf, yf = -xf, -yf
        folded.append(math.degrees(math.atan2(yf, xf)))
    folded.sort()
    min_gap = 180.0 - (folded[-1] - folded[0]) if len(folded) > 1 else 180.0
    for idx in range(len(folded) - 1):
        gap = folded[idx + 1] - folded[idx]
        if gap < min_gap:
            min_gap = gap
    assert min_gap >= 1e-6, f"angle gap {min_gap} deg < 1e-6 deg"


def oracle(text):
    tokens = text.split()
    pos = 0
    length = len(tokens)
    answers = []
    while pos + 1 < length:
        c_cnt = int(tokens[pos])
        p_cnt = int(tokens[pos + 1])
        pos += 2
        if c_cnt < 0 or p_cnt < 0:
            break
        pts = []
        for _ in range(c_cnt):
            pts.append((tokens[pos], tokens[pos + 1], True))
            pos += 2
        for _ in range(p_cnt):
            pts.append((tokens[pos], tokens[pos + 1], False))
            pos += 2
        assert_case_valid(pts, c_cnt, p_cnt)
        answers.append(solve_single_two_pointer(pts))
    return "\n".join(answers) + ("\n" if answers else "")


def format_case(capers, peppers, sep=" ", eol="\n", trailing_blank=True):
    lines = [f"{len(capers)}{sep}{len(peppers)}"]
    for x_str, y_str in capers:
        lines.append(f"{x_str}{sep}{y_str}")
    for x_str, y_str in peppers:
        lines.append(f"{x_str}{sep}{y_str}")
    block = eol.join(lines) + eol
    if trailing_blank:
        block += eol
    return block


def wrap_cases(cases, end_line="-1 -1\n", eol="\n"):
    return "".join(cases) + end_line


def angle_to_xy(deg, radius=10.0, prec=10):
    rad = math.radians(deg)
    x_val = radius * math.cos(rad)
    y_val = radius * math.sin(rad)
    return (f"{x_val:.{prec}f}", f"{y_val:.{prec}f}")


def evenly_spaced_case(total, assign_caper, start_deg=0.123456, radius=10.0, prec=9, jitter=None):
    step = 360.0 / (total + 1)
    capers = []
    peppers = []
    for idx in range(total):
        deg = (start_deg + idx * step) % 360.0
        if jitter is not None:
            deg = (deg + jitter[idx]) % 360.0
        pt = angle_to_xy(deg, radius, prec)
        if assign_caper(idx):
            capers.append(pt)
        else:
            peppers.append(pt)
    return format_case(capers, peppers)


def random_angles(rng, total, min_gap=0.001):
    step = 180.0 / total
    angles = []
    base_offset = rng.uniform(0.0, 180.0)
    max_jitter = max(0.0, (step * 0.5) - min_gap)
    for idx in range(total):
        deg = (base_offset + idx * step + rng.uniform(-max_jitter, max_jitter)) % 180.0
        if rng.random() < 0.5:
            deg += 180.0
        angles.append(deg)
    rng.shuffle(angles)
    return angles


def random_case(rng, total, mode="std"):
    even_half = total // 2
    c_half = rng.randint(0, even_half)
    c_cnt = c_half * 2
    p_cnt = total - c_cnt
    angles = random_angles(rng, total, min_gap=0.0005 if total >= 100 else 0.05)
    capers = []
    peppers = []
    for idx, deg in enumerate(angles):
        if mode == "sci":
            rad = math.exp(rng.uniform(-4.0, 12.0))
            xf = rad * math.cos(math.radians(deg))
            yf = rad * math.sin(math.radians(deg))
            pt = (f"{xf:.9e}", f"{yf:.9e}")
        elif mode == "tiny_coord":
            rad = rng.uniform(0.01, 1000.0)
            xf = rad * math.cos(math.radians(deg))
            yf = rad * math.sin(math.radians(deg))
            pt = (f"{xf:.7f}", f"{yf:.7f}")
        else:
            rad = rng.uniform(0.5, 50.0)
            pt = angle_to_xy(deg, rad, 7)
        if idx < c_cnt:
            capers.append(pt)
        else:
            peppers.append(pt)
    return format_case(capers, peppers)


def verify_oracle():
    s1 = [("1", "1", True), ("1", "0", True), ("0", "1", False), ("-1", "1", False)]
    s2 = [("1", "1", True), ("-1", "1", True), ("0", "1", False), ("0.1", "-1", False)]
    s3 = [("1", "0", True), ("-1", "0.2", True)]
    s4 = [("1", "2", True), ("-1", "2", False), ("-2", "-1", True), ("2", "-1", False)]
    s5 = [("10", "1", True), ("8", "3", True), ("6", "5", False), ("4", "7", False), ("-5", "6", True), ("-7", "4", False)]
    assert solve_exact_brute(s1) == "NO"
    assert solve_single_two_pointer(s1) == "NO"
    assert solve_exact_brute(s2) == "YES"
    assert solve_single_two_pointer(s2) == "YES"
    assert solve_exact_brute(s3) == "YES"
    assert solve_single_two_pointer(s3) == "YES"
    assert solve_exact_brute(s4) == "YES"
    assert solve_single_two_pointer(s4) == "YES"
    assert solve_exact_brute(s5) == solve_single_two_pointer(s5)
    for sample_pts in (
        [("1", "1", True), ("-1", "-1.1", True), ("0", "1", False), ("0.1", "-1", False)],
        [("5", "1", True), ("4", "2", True), ("3", "4", False), ("1", "5", False), ("-1", "5", True), ("-3", "4", True)],
    ):
        assert solve_exact_brute(sample_pts) == solve_single_two_pointer(sample_pts)


def build_suite():
    verify_oracle()
    suite = Suite(
        "CAPPIZZA",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=900000,
        max_output_bytes=40000,
    )

    sample_text = (
        "2 2\n"
        "1 1\n"
        "1 0\n"
        "0 1\n"
        "-1 1\n"
        "\n"
        "2 2\n"
        "1 1\n"
        "-1 1\n"
        "0 1\n"
        "0.1 -1\n"
        "\n"
        "-1 -1\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "two_capers_axes", wrap_cases([
        format_case([("1", "0"), ("0", "1")], []),
        format_case([("-1", "0"), ("0", "-1")], []),
        format_case([("1", "0"), ("-0.1", "-1")], []),
        format_case([("0", "1"), ("-1", "0.2")], []),
    ]))
    suite.add("02_tiny", "two_peppers_only", wrap_cases([
        format_case([], [("1", "0"), ("0", "1")]),
        format_case([], [("-1", "0"), ("0", "-1")]),
        format_case([], [("3.5", "-2.1"), ("-4.2", "1.9")]),
        format_case([], [("0", "5"), ("-0.01", "-5")]),
    ]))
    suite.add("02_tiny", "four_points_mix", wrap_cases([
        format_case([("1", "0"), ("0", "1")], [("-1", "0.2"), ("0.2", "-1")]),
        format_case([("1", "1"), ("2", "1")], [("1", "2"), ("1", "3")]),
        format_case([("1", "1"), ("-1", "-1.1")], [("-1", "1"), ("1", "-1.1")]),
        format_case([("1", "0.1"), ("-1", "0.1")], [("0.1", "1"), ("0.2", "-1")]),
    ]))

    suite.add("03_boundary", "all_capers_max", wrap_cases([
        evenly_spaced_case(30000, lambda i: True, start_deg=0.001, prec=6),
    ]))
    suite.add("03_boundary", "all_peppers_max", wrap_cases([
        evenly_spaced_case(30000, lambda i: False, start_deg=0.002, prec=6),
    ]))
    suite.add("03_boundary", "two_capers_29998_peppers", wrap_cases([
        evenly_spaced_case(30000, lambda i: i in (100, 15101), start_deg=0.003, prec=6),
    ]))
    suite.add("03_boundary", "29998_capers_two_peppers", wrap_cases([
        evenly_spaced_case(30000, lambda i: i not in (200, 250), start_deg=0.004, prec=6),
    ]))

    suite.add("04_structured", "alternating_even", wrap_cases([
        evenly_spaced_case(200, lambda i: i % 2 == 0, start_deg=0.5, prec=8),
        evenly_spaced_case(204, lambda i: i % 2 == 0, start_deg=1.5, prec=8),
        evenly_spaced_case(400, lambda i: i % 2 == 0, start_deg=0.1, prec=8),
    ]))
    suite.add("04_structured", "half_plane_clusters", wrap_cases([
        format_case(
            [angle_to_xy(1.0 + i * 0.5, 10.0, 7) for i in range(100)],
            [angle_to_xy(60.0 + i * 0.5, 10.0, 7) for i in range(100)],
        ),
        format_case(
            [angle_to_xy(1.0 + i * 0.5, 10.0, 7) for i in range(100)],
            [angle_to_xy(181.25 + i * 0.5, 10.0, 7) for i in range(100)],
        ),
        format_case(
            [angle_to_xy(0.5 + i * 1.2, 10.0, 7) for i in range(50)] +
            [angle_to_xy(181.1 + i * 1.2, 10.0, 7) for i in range(50)],
            [angle_to_xy(90.5 + i * 0.6, 10.0, 7) for i in range(50)] +
            [angle_to_xy(270.8 + i * 0.6, 10.0, 7) for i in range(50)],
        ),
    ]))
    suite.add("04_structured", "sorted_and_reversed", wrap_cases([
        format_case(
            [angle_to_xy(10.0 + i * 0.3, 5.0, 8) for i in range(60)],
            [angle_to_xy(200.0 + i * 0.3, 5.0, 8) for i in range(60)],
        ),
        format_case(
            [angle_to_xy(350.0 - i * 0.4, 5.0, 8) for i in range(60)],
            [angle_to_xy(170.2 - i * 0.4, 5.0, 8) for i in range(60)],
        ),
    ]))

    def unique_gap_case(half_c, half_p):
        capers = []
        peppers = []
        for i in range(half_c):
            capers.append(angle_to_xy(1.0 + i * 0.05, 10.0, 9))
        for i in range(half_p):
            peppers.append(angle_to_xy(60.0 + i * 0.05, 10.0, 9))
        for i in range(half_c):
            capers.append(angle_to_xy(181.025 + i * 0.05, 10.0, 9))
        for i in range(half_p):
            peppers.append(angle_to_xy(240.025 + i * 0.05, 10.0, 9))
        return format_case(capers, peppers)

    def no_cut_semi_circle(half_c, half_p):
        capers = [angle_to_xy(1.0 + i * 0.04, 10.0, 9) for i in range(2 * half_c)]
        peppers = [angle_to_xy(90.0 + i * 0.04, 10.0, 9) for i in range(2 * half_p)]
        return format_case(capers, peppers)

    suite.add("05_adversarial", "needle_cut_and_semicircle", wrap_cases([
        unique_gap_case(500, 500),
        no_cut_semi_circle(500, 500),
        unique_gap_case(1000, 1000),
        no_cut_semi_circle(1000, 1000),
    ]))
    suite.add("05_adversarial", "tight_axis_pairs", wrap_cases([
        format_case(
            [angle_to_xy(0.0, 10.0, 12), angle_to_xy(90.0, 10.0, 12)],
            [angle_to_xy(1e-4, 10.0, 12), angle_to_xy(90.0 + 1e-4, 10.0, 12)],
        ),
        format_case(
            [angle_to_xy(180.0 - 1e-4, 10.0, 12), angle_to_xy(360.0 - 3e-4, 10.0, 12)],
            [angle_to_xy(270.0 - 1e-4, 10.0, 12), angle_to_xy(270.0 + 2e-4, 10.0, 12)],
        ),
        format_case(
            [angle_to_xy(0.0, 10.0, 12), angle_to_xy(180.0 + 1e-5, 10.0, 12),
             angle_to_xy(90.0, 10.0, 12), angle_to_xy(270.0 + 1e-5, 10.0, 12)],
            [angle_to_xy(3e-5, 10.0, 12), angle_to_xy(180.0 + 5e-5, 10.0, 12),
             angle_to_xy(90.0 + 3e-5, 10.0, 12), angle_to_xy(270.0 + 5e-5, 10.0, 12)],
        ),
    ]))

    def make_random_block(rng, per_seed):
        blocks = []
        mode = "sci" if rng.random() < 0.25 else "std"
        for idx in range(per_seed):
            total = rng.choice((2, 4, 6, 8, 10, 12, 16, 20, 30))
            if idx == 0 and rng.random() < 0.5:
                total = 50
            blocks.append(random_case(rng, total, mode=mode if idx % 3 == 0 else "tiny_coord"))
        return wrap_cases(blocks)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        base_angles = [15.0, 55.0, 110.0, 160.0]
        from itertools import combinations
        cases_out = []
        for idx, cap_pos in enumerate(combinations(range(4), 2)):
            cap_set = set(cap_pos)
            batch = []
            for mask in range(16):
                capers = []
                peppers = []
                for bit in range(4):
                    deg = base_angles[bit] + (180.0 if (mask >> bit) & 1 else 0.0)
                    pt = angle_to_xy(deg, 10.0, 6)
                    if bit in cap_set:
                        capers.append(pt)
                    else:
                        peppers.append(pt)
                batch.append(format_case(capers, peppers))
            cases_out.append((f"all_2_2_order_{idx}", wrap_cases(batch)))
        return cases_out

    suite.exhaustive_cases(make_exhaustive)

    max_capers = []
    max_peppers = []
    step_max = 360.0 / 30001.0
    for idx in range(30000):
        deg = 0.0005 + idx * step_max
        pt = angle_to_xy(deg, 1234.56789, 12)
        if idx % 2 == 0:
            max_capers.append(pt)
        else:
            max_peppers.append(pt)
    suite.add("08_max_input", "max_30000_high_prec", wrap_cases([
        format_case(max_capers, max_peppers),
    ]))

    tiny_many = []
    for idx in range(12000):
        ang1 = 1.0 + (idx % 170)
        ang2 = 181.5 + ((idx * 7) % 168)
        if idx % 3 == 0:
            tiny_many.append(format_case([angle_to_xy(ang1, 1.0, 3), angle_to_xy(ang2, 1.0, 3)], [], trailing_blank=False))
        elif idx % 3 == 1:
            tiny_many.append(format_case([], [angle_to_xy(ang1, 1.0, 3), angle_to_xy(ang2, 1.0, 3)], trailing_blank=False))
        else:
            tiny_many.append(format_case(
                [angle_to_xy(ang1, 1.0, 3), angle_to_xy(ang1 + 2.0, 1.0, 3)],
                [angle_to_xy(ang1 + 4.0, 1.0, 3), angle_to_xy(ang1 + 6.0, 1.0, 3)],
                trailing_blank=False,
            ))
    suite.add("09_max_output", "many_12000_tiny", wrap_cases(tiny_many))

    suite.add("10_format", "blanks_and_spaces", (
        "\n\n  2   2  \n"
        "  +1   +1 \n"
        " 1.000   0.000 \n"
        "   0   1  \n"
        "  -1   1  \n"
        "\n\n\n"
        "2 2\r\n"
        "1 1\r\n"
        "-1 1\r\n"
        "0 1\r\n"
        "0.1 -1\r\n"
        "-1 -1\r\n"
    ), raw=True)
    suite.add("10_format", "no_blanks_between_cases", wrap_cases([
        format_case([("1", "1"), ("1", "0")], [("0", "1"), ("-1", "1")], trailing_blank=False),
        format_case([("1", "1"), ("-1", "1")], [("0", "1"), ("0.1", "-1")], trailing_blank=False),
        format_case([("1", "0"), ("0", "1")], [], trailing_blank=False),
    ]))

    state_blocks = []
    for size in (2, 4, 20, 200, 2000, 2, 200, 4, 1000, 2):
        if size == 2:
            state_blocks.append(format_case([("1", "0"), ("0", "1")], []))
        else:
            half = size // 4
            rem = (size // 2) - half
            state_blocks.append(no_cut_semi_circle(half, rem))
            state_blocks.append(unique_gap_case(half, rem))
    suite.add("11_state", "mixed_sizes_yes_no", wrap_cases(state_blocks))

    suite.add("12_numeric", "extreme_exponents", wrap_cases([
        format_case(
            [("1e300", "1e300"), ("-1e300", "1e300")],
            [("0", "1e300"), ("0.1e300", "-1e300")],
        ),
        format_case(
            [("1e-300", "1e-300"), ("-1e-300", "1e-300")],
            [("0", "1e-300"), ("0.1e-300", "-1e-300")],
        ),
        format_case(
            [("1e350", "1e350"), ("1e-350", "0")],
            [("0", "1e350"), ("-1e350", "1e350")],
        ),
        format_case(
            [("1e200", "1e199"), ("-1e250", "-2e249")],
            [("1e100", "-1e99"), ("-1e150", "3e149")],
        ),
        format_case(
            [("1.234567890123456789012345e150", "9.876543210987654321098765e149"),
             ("-1.0", "-0.0")],
            [("-0.0", "1.0"), ("-2.0e-180", "5.0e-180")],
        ),
    ]))

    long_blocks = []
    for run_idx in range(4):
        long_blocks.append(evenly_spaced_case(
            30000,
            lambda i, r=run_idx: (i + r) % 2 == 0,
            start_deg=0.01 * (run_idx + 1),
            prec=6,
        ))
    suite.add("13_long_run", "four_max_30000_cases", wrap_cases(long_blocks))

    extreme_capers_yes = []
    extreme_peppers_yes = []
    for idx in range(30000):
        deg = 0.0001 + idx * (360.0 / 30001.0)
        exp_str = "250" if idx % 2 == 0 else "-250"
        rad = math.radians(deg)
        xc = math.cos(rad)
        yc = math.sin(rad)
        x_val = f"{xc:.10f}e{exp_str}"
        y_val = f"{yc:.10f}e{exp_str}"
        if idx < 15000:
            extreme_capers_yes.append((x_val, y_val))
        else:
            extreme_peppers_yes.append((x_val, y_val))
    suite.add("14_extreme", "max_30000_extreme_scales", wrap_cases([
        format_case(extreme_capers_yes, extreme_peppers_yes),
        evenly_spaced_case(30000, lambda i: i < 15000, start_deg=0.0003, radius=1e12, prec=4),
    ]))

    suite.add("15_envelope", "no_trailing_newline_and_weird_tokens", (
        "\t  0002\t0002  \r\n"
        " \t \r\n"
        "001.000\t+1.\r\n"
        ".5\t-.0\r\n"
        "0.0\t1.2E+03\r\n"
        "-1.\t.5\r\n"
        "\t  \r\n"
        "02   02\r\n"
        "1.0e+0 1.0e+0\r\n"
        "-1.0 1.0\r\n"
        "0.0 1.0\r\n"
        "1.0e-1 -1.0\r\n"
        "-1 -1"
    ), raw=True)

    suite.skip(
        "16_recursion",
        "No recursion or graph traversal exists; points are folded and swept iteratively over a flat array."
    )

    suite.add("17_memory", "max_30000_repeated_flip", wrap_cases([
        evenly_spaced_case(30000, lambda i: (i // 3) % 2 == 0, start_deg=0.007, prec=7),
        evenly_spaced_case(30000, lambda i: i % 4 in (0, 1), start_deg=0.009, prec=7),
    ]))

    prec_capers = []
    prec_peppers = []
    for k in range(20):
        base = 8.9 * k
        prec_capers.append(angle_to_xy(base, 100.0, 14))
        prec_peppers.append(angle_to_xy(base + 2e-6, 100.0, 14))
    suite.add("18_precision", "micro_degree_pairs", wrap_cases([
        format_case(prec_capers, prec_peppers),
        format_case(
            [("1.0", "1e-7"), ("-1.0", "1e-7"), ("1e-7", "1.0"), ("-1e-7", "1.0")],
            [("1.0", "1.5e-7"), ("-1.0", "1.5e-7"), ("1.5e-7", "1.0"), ("-1.5e-7", "1.0")],
        ),
        format_case(
            [("1.0", "0.0"), ("-1.0", "2e-7")],
            [("1.0", "2e-7"), ("-1.0", "4e-7")],
        ),
        format_case(
            [("10000000.0", "0.3"), ("-10000000.0", "0.3")],
            [("10000000.0", "0.5"), ("-10000000.0", "0.5")],
        ),
    ]))

    suite.skip(
        "19_collision",
        "The algorithm uses no hash tables or hash containers; points are ordered directly by slope key with radix sort."
    )

    suite.add("20_heuristic_trap", "oblique_and_clustered_traps", wrap_cases([
        format_case(
            [angle_to_xy(20.0, 5.0, 8), angle_to_xy(210.0, 5.0, 8)],
            [angle_to_xy(25.0, 5.0, 8), angle_to_xy(205.5, 5.0, 8)],
        ),
        format_case(
            [angle_to_xy(10.0, 5.0, 8), angle_to_xy(20.0, 5.0, 8),
             angle_to_xy(195.0, 5.0, 8), angle_to_xy(215.0, 5.0, 8)],
            [angle_to_xy(30.0, 5.0, 8), angle_to_xy(40.0, 5.0, 8),
             angle_to_xy(100.0, 5.0, 8), angle_to_xy(110.0, 5.0, 8)],
        ),
        format_case(
            [angle_to_xy(10.0, 5.0, 8), angle_to_xy(50.0, 5.0, 8),
             angle_to_xy(130.0, 5.0, 8), angle_to_xy(170.0, 5.0, 8)],
            [angle_to_xy(30.0, 5.0, 8), angle_to_xy(70.0, 5.0, 8),
             angle_to_xy(110.0, 5.0, 8), angle_to_xy(150.0, 5.0, 8)],
        ),
        format_case(
            [angle_to_xy(37.0, 5.0, 8), angle_to_xy(38.0, 5.0, 8),
             angle_to_xy(217.5, 5.0, 8), angle_to_xy(218.5, 5.0, 8)],
            [angle_to_xy(39.0, 5.0, 8), angle_to_xy(40.0, 5.0, 8),
             angle_to_xy(219.5, 5.0, 8), angle_to_xy(220.5, 5.0, 8)],
        ),
    ]))

    report = suite.write()
    print(f"CAPPIZZA generated {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
