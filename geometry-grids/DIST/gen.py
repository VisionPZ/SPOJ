#!/usr/bin/env python3
from collections import Counter
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

SAMPLE = """1
3
1 2 0
4 5 1
2 4 2
"""


def axis_derivative(t, buckets):
    total = Decimal(0)
    for coord, w in buckets[1]:
        if t > coord:
            total += w
        elif t < coord:
            total -= w
    for coord, w in buckets[2]:
        total += 2 * w * (t - coord)
    for coord, w in buckets[3]:
        diff = t - coord
        if diff >= 0:
            total += 3 * w * diff * diff
        else:
            total -= 3 * w * diff * diff
    return total


def axis_value(t, buckets):
    total = Decimal(0)
    for coord, w in buckets[1]:
        diff = t - coord
        total += w * (diff if diff >= 0 else -diff)
    for coord, w in buckets[2]:
        diff = t - coord
        total += w * diff * diff
    for coord, w in buckets[3]:
        diff = t - coord
        ad = diff if diff >= 0 else -diff
        total += w * ad * ad * ad
    return total


def solve_axis_decimal(counts):
    buckets = {
        1: sorted(counts[1].items()),
        2: sorted(counts[2].items()),
        3: sorted(counts[3].items()),
    }
    coords = sorted({c for p in (1, 2, 3) for c, _ in buckets[p]})
    if not coords:
        return Decimal(0)
    best = None
    for c in coords:
        val = axis_value(Decimal(c), buckets)
        if best is None or val < best:
            best = val
    for i in range(len(coords) - 1):
        lo = Decimal(coords[i])
        hi = Decimal(coords[i + 1])
        eps = Decimal("1e-30")
        d_lo = axis_derivative(lo + eps, buckets)
        d_hi = axis_derivative(hi - eps, buckets)
        if d_lo < 0 and d_hi > 0:
            left = lo
            right = hi
            for _ in range(180):
                mid = (left + right) / 2
                if axis_derivative(mid, buckets) < 0:
                    left = mid
                else:
                    right = mid
            val = axis_value((left + right) / 2, buckets)
            if val < best:
                best = val
            break
    return best


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t_count = int(tokens[pos])
    pos += 1
    out_lines = []
    with localcontext() as ctx:
        ctx.prec = 80
        ctx.rounding = ROUND_HALF_EVEN
        quant = Decimal("0.001")
        for _ in range(t_count):
            n = int(tokens[pos])
            pos += 1
            zero_count = 0
            cx = {1: Counter(), 2: Counter(), 3: Counter()}
            cy = {1: Counter(), 2: Counter(), 3: Counter()}
            for _ in range(n):
                x = int(tokens[pos])
                y = int(tokens[pos + 1])
                p = int(tokens[pos + 2])
                pos += 3
                if p == 0:
                    zero_count += 1
                else:
                    cx[p][x] += 1
                    cy[p][y] += 1
            total = Decimal(2 * zero_count) + solve_axis_decimal(cx) + solve_axis_decimal(cy)
            rounded = total.quantize(quant, rounding=ROUND_HALF_EVEN)
            out_lines.append(f"{rounded:.3f}")
    return "\n".join(out_lines) + "\n"


def format_case(blocks):
    lines = [str(len(blocks))]
    for pts in blocks:
        lines.append(str(len(pts)))
        for x, y, p in pts:
            lines.append(f"{x} {y} {p}")
    return "\n".join(lines) + "\n"


def make_max_lines(blocks_spec):
    parts = [f"{len(blocks_spec)}\n"]
    for count_pairs in blocks_spec:
        total = sum(cnt for cnt, _ in count_pairs)
        parts.append(f"{total}\n")
        for cnt, line in count_pairs:
            parts.append((line + "\n") * cnt)
    return "".join(parts)


def verify_oracle():
    assert oracle(SAMPLE) == "4.500\n"
    assert oracle("1\n1\n5 -7 0\n") == "2.000\n"
    assert oracle("1\n1\n5 -7 3\n") == "0.000\n"
    tie = [(0, 0, 2)] * 500 + [(1, 0, 1)]
    assert oracle(format_case([tie])) == "1.000\n"


def main():
    verify_oracle()
    suite = Suite(
        "DIST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=14_000_000,
        max_output_bytes=200,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_p0", format_case([[(0, 0, 0)]]))
    suite.add("02_tiny", "single_p1", format_case([[(-5, 9, 1)]]))
    suite.add("02_tiny", "single_p2", format_case([[(1000, -1000, 2)]]))
    suite.add("02_tiny", "single_p3", format_case([[(-1000, 1000, 3)]]))
    suite.add("02_tiny", "two_same", format_case([[(3, -3, 2), (3, -3, 2)]]))
    suite.add("02_tiny", "two_opp_p1", format_case([[(-1, -1, 1), (1, 1, 1)]]))
    suite.add("02_tiny", "two_opp_p2", format_case([[(-1, 0, 2), (1, 0, 2)]]))
    suite.add("02_tiny", "two_opp_p3", format_case([[(-1, -2, 3), (1, 2, 3)]]))

    suite.add("03_boundary", "all_neg1000_p0", format_case([[(-1000, -1000, 0)] * 50]))
    suite.add("03_boundary", "all_pos1000_p1", format_case([[(1000, 1000, 1)] * 50]))
    suite.add("03_boundary", "all_neg1000_p2", format_case([[(-1000, 1000, 2)] * 50]))
    suite.add("03_boundary", "all_pos1000_p3", format_case([[(1000, -1000, 3)] * 50]))
    suite.add("03_boundary", "split_p1_even", format_case([[(-1000, -1000, 1)] * 100 + [(1000, 1000, 1)] * 100]))
    suite.add("03_boundary", "split_p1_odd", format_case([[(-1000, -1000, 1)] * 101 + [(1000, 1000, 1)] * 100]))
    suite.add("03_boundary", "split_p2", format_case([[(-1000, -1000, 2)] * 100 + [(1000, 1000, 2)] * 100]))
    suite.add("03_boundary", "split_p3", format_case([[(-1000, -1000, 3)] * 100 + [(1000, 1000, 3)] * 100]))
    suite.add("03_boundary", "one_full_n", make_max_lines([[(50000, "-1000 -1000 3"), (50000, "1000 1000 3")]]))

    suite.add("04_structured", "sorted_inc", format_case([[(i, i, i % 4) for i in range(-100, 101)]]))
    suite.add("04_structured", "sorted_dec", format_case([[(i, -i, (i + 1) % 4) for i in range(100, -101, -1)]]))
    suite.add("04_structured", "all_equal_mixed_p", format_case([[(7, -7, p) for p in range(4)] * 25]))
    suite.add("04_structured", "alternating_ext", format_case([[(-1000 if i % 2 == 0 else 1000, 1000 if i % 2 == 0 else -1000, 3) for i in range(200)]]))
    suite.add("04_structured", "arith_step", format_case([[(i * 10, -i * 10, 2 if i % 2 == 0 else 3) for i in range(-50, 51)]]))

    suite.add("05_adversarial", "p3_neg_lead_root", format_case([[(0, 0, 3), (1, 1, 3), (2, 2, 3), (3, 3, 3), (4, 4, 3)] + [(0, 0, 2)] * 2]))
    suite.add("05_adversarial", "p_neg_case", format_case([[(0, 0, 2)] * 10 + [(1, 1, 3)] * 6 + [(2, 2, 1)] * 3]))
    suite.add("05_adversarial", "huge_f2_tiny_f3", format_case([[(-1000, -1000, 3)] * 5000 + [(1000, 1000, 3)] * 5001]))
    suite.add("05_adversarial", "skewed_p3_cluster", format_case([[(-1000, 0, 3)] * 1 + [(0, 0, 3)] * 10000 + [(1, 0, 1)] * 5000]))
    suite.add("05_adversarial", "near_int_right", format_case([[(0, 0, 2)] * 10000 + [(1, 1, 3)] * 1]))
    suite.add("05_adversarial", "near_int_left", format_case([[(0, 0, 1)] * 1 + [(1, 1, 2)] * 10000]))

    def make_random_block(rng, per_seed):
        t_cnt = rng.randint(1, 5)
        blocks = []
        for _ in range(t_cnt):
            n = rng.randint(1, per_seed)
            mode = rng.randint(0, 3)
            pts = []
            for _ in range(n):
                if mode == 0:
                    x = rng.randint(-1000, 1000)
                    y = rng.randint(-1000, 1000)
                    p = rng.randint(0, 3)
                elif mode == 1:
                    x = rng.randint(-5, 5)
                    y = rng.randint(-5, 5)
                    p = rng.choice([2, 3])
                elif mode == 2:
                    x = rng.choice([-1000, -999, 0, 999, 1000])
                    y = rng.choice([-1000, -999, 0, 999, 1000])
                    p = rng.choice([0, 1, 2, 3])
                else:
                    x = rng.randint(-20, 20)
                    y = rng.randint(-20, 20)
                    p = rng.choice([0, 1])
                pts.append((x, y, p))
            blocks.append(pts)
        return format_case(blocks)

    suite.random_cases(make_random_block, seeds=32, per_seed=120)

    def make_exhaustive():
        items = []
        idx = 0
        for p1 in range(4):
            for p2 in range(4):
                pts = [(-1, -1, p1), (1, 0, p2)]
                items.append((f"e{idx:02d}", format_case([pts])))
                idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_spec = [[(50000, "-1000 -1000 3"), (50000, "1000 -1000 3")]] * 5 + [
        [(50000, "-1000 1000 3"), (50000, "1000 1000 3")]
    ] * 5
    suite.add("08_max_input", "ten_full_neg_pos", make_max_lines(max_in_spec))

    max_out_spec = [[(50000, "-1000 -1000 3"), (50000, "1000 1000 3")]] * 10
    suite.add("09_max_output", "ten_full_2e14", make_max_lines(max_out_spec))

    suite.add(
        "10_format",
        "blank_and_spaces",
        "\n  2  \n\n  3\n   1   2   0  \n  4  5  1\n\n2   4   2   \n\n1\n  -1000   1000   3  \n",
        raw=True,
        expected="4.500\n0.000\n",
    )

    state_blocks = [
        [(-1000, -1000, 3)] * 500 + [(1000, 1000, 3)] * 500,
        [(0, 0, 0)],
        [(-10, -10, 1), (10, 10, 1)],
        [(0, 0, 2)] * 50 + [(1, 1, 2)] * 50,
        [(-1000, 1000, 3)],
        [(5, 5, 0)] * 10,
        [(-1, 2, 1), (3, 4, 2), (5, 6, 3)],
        [(0, 0, 3)] * 200 + [(1000, 1000, 3)] * 200,
        [(9, 9, 0)],
        [(100, -100, 1), (-100, 100, 2)],
    ]
    suite.add("11_state", "ten_mixed_reset", format_case(state_blocks))

    suite.add("12_numeric", "max_total_single", format_case([[(-1000, 1000, 3)] * 50000 + [(1000, -1000, 3)] * 50000]))
    suite.add("12_numeric", "max_p2_single", format_case([[(-1000, -1000, 2)] * 50000 + [(1000, 1000, 2)] * 50000]))
    suite.add("12_numeric", "max_p1_single", format_case([[(-1000, -1000, 1)] * 50000 + [(1000, 1000, 1)] * 50000]))
    suite.add("12_numeric", "max_p0_single", format_case([[(-1000, -1000, 0)] * 100000]))

    long_spec = [[(25000, "0 0 0"), (25000, "1 1 1"), (25000, "0 1 2"), (25000, "1 0 3")]] * 10
    suite.add("13_long_run", "ten_full_small_coords", make_max_lines(long_spec))

    ext_spec = [
        [
            (25000, "-1000 1000 3"),
            (25000, "1000 -1000 3"),
            (25000, "-999 999 2"),
            (25000, "999 -999 1"),
        ]
    ] * 10
    suite.add("14_extreme", "combined_maxima", make_max_lines(ext_spec))

    env_text = "02\r\n\t0003\r\n0001\t0002\t00\r\n0004 0005 0001   \r\n0002\t0004\t0002\r\n0002\r\n-0001 -0002 03\r\n0001 0002 03"
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_text, raw=True, expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "Algorithm sweeps a fixed 2001-bucket array iteratively with zero recursion.",
    )

    all_coords_pts = []
    for c in range(-1000, 1001):
        all_coords_pts.append((c, -c, c & 3))
    suite.add("17_memory", "all_2001_buckets", format_case([all_coords_pts * 10]))

    suite.add("18_precision", "half_tie_p2_even", format_case([[(0, 0, 2)] * 500 + [(1, 0, 1)]]))
    suite.add("18_precision", "half_tie_p2_odd", format_case([[(0, 0, 2)] * 500 + [(1, 0, 1), (0, 0, 0)]]))
    suite.add("18_precision", "combine_0004_0004", format_case([[(0, 0, 2)] * 625 + [(1, 0, 1), (0, 1, 1)]]))
    suite.add("18_precision", "perfect_sq_disc_p3", format_case([[(0, 0, 3)] * 1 + [(1, 1, 3)] * 1 + [(0, 0, 1)] * 3]))
    suite.add("18_precision", "huge_f0_plus_frac", format_case([[(-1000, -1000, 3)] * 50000 + [(1000, 1000, 3)] * 49999 + [(0, 0, 2)]]))
    suite.add("18_precision", "irrational_p_neg", format_case([[(0, 0, 3)] * 2 + [(1, 1, 3)] * 5 + [(0, 0, 2)] * 3 + [(1, 1, 1)] * 7]))
    suite.add("18_precision", "irrational_p_pos_large_f2", format_case([[(-1000, -1000, 3)] * 49000 + [(1000, 1000, 3)] * 49001 + [(0, 0, 2)] * 1999]))
    suite.add("18_precision", "both_axes_irrational", format_case([[(-1, -2, 3), (0, 0, 3), (1, 1, 3), (2, 3, 2), (1, -1, 1)]]))

    suite.add("19_collision", "same_point_all_p", format_case([[(42, -42, i % 4) for i in range(400)]]))
    suite.add("19_collision", "tight_window", format_case([[(-1 + (i % 3), -1 + ((i // 3) % 3), i % 4) for i in range(300)]]))

    suite.add("20_heuristic_trap", "p0_zero_trap", format_case([[(1, 1, 0)] * 5 + [(2, 2, 1), (3, 3, 2)]]))
    suite.add("20_heuristic_trap", "median_fails_p3", format_case([[(0, 0, 3)] * 5 + [(1, 1, 1)] * 4 + [(10, 10, 1)] * 4]))
    suite.add("20_heuristic_trap", "mean_fails_p1", format_case([[(0, 0, 1)] * 10 + [(1000, 1000, 1)]]))
    suite.add("20_heuristic_trap", "int_coord_fails", format_case([[(0, 0, 2), (1, 1, 2)]]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"({report['total_input_bytes']} B in, {report['total_output_bytes']} B out)"
    )


if __name__ == "__main__":
    main()
