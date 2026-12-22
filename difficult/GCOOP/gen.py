#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from pathlib import Path
import sys

getcontext().prec = 50

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SQRT3 = Decimal(3).sqrt()
HALF = Decimal(1) / Decimal(2)
QUANT = Decimal("0.0001")
ZERO = Decimal(0)


def bbox_area(points):
    xs = [pt[0] for pt in points]
    ys = [pt[1] for pt in points]
    return (max(xs) - min(xs)) * (max(ys) - min(ys))


def rect_with_triangle(tri_side, width, height):
    t = Decimal(str(tri_side))
    w = Decimal(str(width))
    h = Decimal(str(height))
    tri_h = t * SQRT3 * HALF
    tri_pts = [(ZERO, ZERO), (t, ZERO), (t * HALF, tri_h)]
    below = [(ZERO, -h), (w, -h), (w, ZERO), (ZERO, ZERO)]
    beside = [(t, ZERO), (t + w, ZERO), (t + w, h), (t, h)]
    best = min(bbox_area(tri_pts + below), bbox_area(tri_pts + beside))
    if h <= tri_h:
        left_x = t - (tri_h - h) / SQRT3
        tucked = [(left_x, tri_h - h), (left_x + w, tri_h - h), (left_x + w, tri_h), (left_x, tri_h)]
        best = min(best, bbox_area(tri_pts + tucked))
    return best


def tri_with_triangle(first_side, second_side):
    a_val = Decimal(str(first_side))
    b_val = Decimal(str(second_side))
    big = max(a_val, b_val)
    small = min(a_val, b_val)
    big_h = big * SQRT3 * HALF
    small_h = small * SQRT3 * HALF
    tri_big = [(ZERO, ZERO), (big, ZERO), (big * HALF, big_h)]
    tri_inv_top = [
        (big * HALF, big_h),
        (big * HALF + small, big_h),
        (big * HALF + small * HALF, big_h - small_h),
    ]
    tri_inv_bot = [
        (big, ZERO),
        (big - small * HALF, small_h),
        (big + small * HALF, small_h),
    ]
    tri_same = [(big, ZERO), (big + small, ZERO), (big + small * HALF, small_h)]
    tri_mirror = [(ZERO, ZERO), (small, ZERO), (small * HALF, -small_h)]
    candidates = [
        bbox_area(tri_big + tri_inv_top),
        bbox_area(tri_big + tri_inv_bot),
        bbox_area(tri_big + tri_same),
        bbox_area(tri_big + tri_mirror),
    ]
    return min(candidates)


def format_decimal(value):
    return str(value.quantize(QUANT, rounding=ROUND_HALF_EVEN))


def solve_tuple(t1, a, l, b, t2, r):
    sq = rect_with_triangle(t1, a, a)
    rc = min(rect_with_triangle(t1, l, b), rect_with_triangle(t1, b, l))
    ci = rect_with_triangle(t1, 2 * r, 2 * r)
    tt = tri_with_triangle(t1, t2)
    return " ".join(format_decimal(v) for v in (sq, rc, ci, tt))


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    lines = []
    pos = 1
    for _ in range(count):
        vals = [Decimal(tokens[pos + offset]) for offset in range(6)]
        pos += 6
        lines.append(solve_tuple(*vals))
    return "\n".join(lines) + "\n"


def format_case(rows):
    return str(len(rows)) + "\n" + "\n".join(" ".join(str(v) for v in row) for row in rows) + "\n"


assert oracle("1\n2 2 2 3 2 1\n") == "7.4641 9.4641 7.4641 5.1962\n"
assert solve_tuple(1, 1, 1, 1, 1, 1) == "1.8660 1.8660 5.7321 1.2990"
assert solve_tuple(10, 5, 2, 8, 5, 3) == "111.6025 100.6218 125.2628 86.6025"
assert solve_tuple(100, 100, 100, 100, 100, 100) == "18660.2540 18660.2540 57320.5081 12990.3811"
assert solve_tuple(10, 1, 1, 8, 5, 1) == "86.6025 91.9615 86.6025 86.6025"


def main():
    suite = Suite(
        "GCOOP",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=483,
        max_output_bytes=880,
    )

    suite.sample("1\n2 2 2 3 2 1\n")

    suite.add("02_tiny", "all_ones", format_case([(1, 1, 1, 1, 1, 1)]))
    suite.add("02_tiny", "one_and_two", format_case([(1, 2, 1, 2, 1, 1), (2, 1, 2, 1, 1, 1)]))
    suite.add("02_tiny", "small_mix", format_case([(3, 2, 1, 3, 2, 1), (2, 3, 3, 1, 3, 2)]))

    suite.add("03_boundary", "all_max", format_case([(100, 100, 100, 100, 100, 100)]))
    suite.add("03_boundary", "t1_min_others_max", format_case([(1, 100, 100, 100, 100, 100)]))
    suite.add("03_boundary", "t1_max_others_min", format_case([(100, 1, 1, 1, 1, 1)]))
    suite.add("03_boundary", "rect_extremes", format_case([(50, 50, 1, 100, 50, 50), (50, 50, 100, 1, 50, 50)]))
    suite.add("03_boundary", "half_triangle_edge", format_case([(100, 93, 93, 94, 49, 50), (100, 94, 94, 93, 50, 49), (100, 92, 92, 95, 51, 51)]))

    suite.add("04_structured", "ascending_t1", format_case([(k, k, k, k + 1, k, max(1, k // 2)) for k in range(1, 21)]))
    suite.add("04_structured", "descending_t1", format_case([(k, 101 - k, k, 101 - k, 101 - k, k) for k in range(100, 80, -1)]))
    suite.add("04_structured", "all_equal_rows", format_case([(7, 7, 7, 7, 7, 7)] * 20))
    suite.add("04_structured", "alternating_min_max", format_case([(1, 100, 1, 100, 1, 100) if i % 2 == 0 else (100, 1, 100, 1, 100, 1) for i in range(20)]))

    suite.add("05_adversarial", "crossover_square_circle", format_case([(t, int(t * 0.93), int(t * 0.93) + 1, t, t // 2 + 1, max(1, t // 2)) for t in range(10, 100, 5)]))
    suite.add("05_adversarial", "crossover_tri_half", format_case([(2 * k, k, 2 * k, k, k, k) for k in range(1, 11)] + [(2 * k, k, k, 2 * k, k + 1, k) for k in range(1, 11)]))
    suite.add("05_adversarial", "radius_vs_side", format_case([(2 * r, 2 * r, 2 * r, 2 * r, 2 * r, r) for r in range(1, 21)]))

    def make_random(rng, per_seed):
        rows = []
        for _ in range(per_seed):
            if rng.random() < 0.25:
                rows.append(tuple(rng.randint(1, 10) for _ in range(6)))
            else:
                rows.append(tuple(rng.randint(1, 100) for _ in range(6)))
        return format_case(rows)

    suite.random_cases(make_random, seeds=32, per_seed=20)

    exhaustive_rows = []
    for t1 in (1, 2, 3):
        for a in (1, 2):
            for l in (1, 2):
                for b in (1, 3):
                    for t2 in (1, 2):
                        for r in (1, 2):
                            exhaustive_rows.append((t1, a, l, b, t2, r))
    for chunk_idx in range(0, len(exhaustive_rows), 20):
        suite.add("07_exhaustive", f"grid_{chunk_idx // 20:02d}", format_case(exhaustive_rows[chunk_idx:chunk_idx + 20]))

    max_in_rows = [(100, 100, 100, 100, 100, 100)] * 19 + [(100, 100, 100, 100, 100, 99)]
    suite.add("08_max_input", "near_max_20_rows", format_case(max_in_rows))

    max_out_rows = [(100, 100, 100, 100, 100, 100)] * 20
    suite.add("09_max_output", "max_20_rows", format_case(max_out_rows))

    suite.add("10_format", "blank_lines", "3\n\n2 2 2 3 2 1\n\n\n10 5 2 8 5 3\n\n100 100 100 100 100 100\n\n", raw=True, expected=oracle("3\n2 2 2 3 2 1\n10 5 2 8 5 3\n100 100 100 100 100 100\n"))
    suite.add("10_format", "extra_spaces", "  2  \n  2   2   2   3   2   1  \n  1   1   1   1   1   1  \n", raw=True, expected=oracle("2\n2 2 2 3 2 1\n1 1 1 1 1 1\n"))

    suite.add("11_state", "repeated_identical", format_case([(2, 2, 2, 3, 2, 1)] * 20))
    suite.add("11_state", "large_then_tiny", format_case([(100, 100, 100, 100, 100, 100), (1, 1, 1, 1, 1, 1)] * 10))

    suite.add("12_numeric", "max_product_area", format_case([(100, 100, 100, 100, 100, 100), (99, 100, 99, 100, 99, 100), (100, 99, 100, 99, 100, 99)]))
    suite.add("12_numeric", "integer_output_boundaries", format_case([(1, 10, 10, 10, 1, 10), (10, 9, 9, 9, 1, 5), (100, 90, 90, 90, 1, 45)]))

    suite.add("13_long_run", "twenty_varied_large", format_case([(100 - i % 5, 99 - i % 7, 98 - i % 6, 97 - i % 8, 96 - i % 9, 95 - i % 10) for i in range(20)]))

    suite.add("14_extreme", "combined_extremes", format_case([(100, 100, 100, 100, 100, 100), (1, 100, 100, 1, 100, 100), (100, 1, 1, 100, 1, 100), (100, 93, 1, 100, 50, 100)] * 5))

    suite.add("15_envelope", "no_trailing_nl", "2\n2 2 2 3 2 1\n10 5 2 8 5 3", raw=True, expected=oracle("2\n2 2 2 3 2 1\n10 5 2 8 5 3\n"))
    suite.add("15_envelope", "crlf_tabs_leading_zeros", "002\r\n002\t002\t002\t003\t002\t001  \r\n010\t005\t002\t008\t005\t003\r\n", raw=True, expected=oracle("2\n2 2 2 3 2 1\n10 5 2 8 5 3\n"))

    suite.skip("16_recursion", "The statement computes four closed-form areas per test case with no recursive tree or graph structure.")
    suite.skip("17_memory", "The statement bounds t to 20 and all six sides to 100, so no large array or table is allocated.")

    suite.add("18_precision", "rounding_edges", format_case([
        (22, 99, 99, 98, 22, 50),
        (11, 99, 99, 99, 11, 49),
        (37, 34, 35, 34, 18, 17),
        (37, 35, 34, 35, 19, 18),
        (73, 68, 67, 68, 36, 34),
        (73, 69, 68, 69, 37, 35),
        (97, 90, 91, 90, 48, 45),
        (97, 91, 90, 91, 49, 46),
    ]))
    suite.add("18_precision", "near_crossover_ratios", format_case([
        (10, 9, 9, 10, 5, 5),
        (10, 10, 10, 9, 5, 4),
        (20, 18, 18, 19, 10, 9),
        (20, 19, 19, 18, 11, 10),
        (43, 40, 40, 41, 21, 20),
        (43, 41, 41, 40, 22, 21),
    ]))

    suite.skip("19_collision", "The statement has fixed geometric shapes per test case and requires no hashing, map, or keyed container.")

    suite.add("20_heuristic_trap", "naive_formula_traps", format_case([
        (100, 1, 1, 100, 50, 1),
        (100, 80, 100, 1, 51, 50),
        (2, 2, 100, 1, 2, 1),
        (2, 2, 1, 100, 1, 1),
        (50, 46, 46, 47, 25, 23),
        (50, 47, 47, 46, 26, 24),
        (80, 74, 1, 80, 40, 37),
        (80, 75, 80, 1, 41, 38),
        (10, 1, 1, 8, 5, 1),
        (10, 5, 2, 8, 5, 3),
    ]))
    suite.add("18_precision", "float_inputs", "3\n2.5 2.0 2.5 3.5 2.0 1.5\n10.25 1.5 1.25 8.5 5.5 1.25\n99.5 31.25 20.5 75.75 49.75 15.5\n")

    suite.write()


if __name__ == "__main__":
    main()
