#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COORD = 10000
MAX_T = 10000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_COORD} {MAX_COORD}\n")
MAX_OUTPUT_BYTES = MAX_T * len("4168333516670000\n")

POWER0 = [i for i in range(MAX_COORD + 1)]
POWER1 = [0] * (MAX_COORD + 1)
POWER2 = [0] * (MAX_COORD + 1)
POWER3 = [0] * (MAX_COORD + 1)
for val in range(1, MAX_COORD + 1):
    POWER1[val] = POWER1[val - 1] + val
    POWER2[val] = POWER2[val - 1] + val * val
    POWER3[val] = POWER3[val - 1] + val * val * val


def range_sum(prefix, left, right):
    if left > right:
        return 0
    return prefix[right] - prefix[left - 1]


def count_triangles_sum(width, height):
    if width < height:
        width, height = height, width
    if height == 0:
        return 0
    width_span = width + 1
    height_span = height + 1

    p1_all = POWER1[height]
    p2_all = POWER2[height]
    p3_all = POWER3[height]

    term1_main = 2 * (
        2 * width_span * height_span * p1_all
        - (2 * width_span + 3 * height_span) * p2_all
        + 3 * p3_all
    )
    split1 = width // 2 + 1
    r0_1 = range_sum(POWER0, split1, height)
    r1_1 = range_sum(POWER1, split1, height)
    r2_1 = range_sum(POWER2, split1, height)
    r3_1 = range_sum(POWER3, split1, height)
    term1_corr = 2 * (
        height_span * width_span * width_span * r0_1
        - (width_span * width_span + 4 * height_span * width_span) * r1_1
        + (4 * width_span + 4 * height_span) * r2_1
        - 4 * r3_1
    )

    term2_main = 2 * (
        2 * width_span * height_span * p1_all
        - (3 * width_span + 2 * height_span) * p2_all
        + 3 * p3_all
    )
    split2 = height // 2 + 1
    r0_2 = range_sum(POWER0, split2, height)
    r1_2 = range_sum(POWER1, split2, height)
    r2_2 = range_sum(POWER2, split2, height)
    r3_2 = range_sum(POWER3, split2, height)
    term2_corr = 2 * (
        width_span * height_span * height_span * r0_2
        - (height_span * height_span + 4 * width_span * height_span) * r1_2
        + (4 * height_span + 4 * width_span) * r2_2
        - 4 * r3_2
    )
    return term1_main + term1_corr + term2_main + term2_corr


def count_triangles_brute_points(width, height):
    points = [(x, y) for x in range(width + 1) for y in range(height + 1)]
    total = 0
    count = len(points)
    for first in range(count):
        x1, y1 = points[first]
        for second in range(first + 1, count):
            x2, y2 = points[second]
            d12 = (x1 - x2) ** 2 + (y1 - y2) ** 2
            for third in range(second + 1, count):
                x3, y3 = points[third]
                d23 = (x2 - x3) ** 2 + (y2 - y3) ** 2
                d31 = (x3 - x1) ** 2 + (y3 - y1) ** 2
                if (
                    (d12 == d23 and d12 + d23 == d31)
                    or (d23 == d31 and d23 + d31 == d12)
                    or (d31 == d12 and d31 + d12 == d23)
                ):
                    total += 1
    return total


def count_triangles_direct_legs(width, height):
    if width < height:
        width, height = height, width
    total = 0
    for leg_max in range(1, height + 1):
        span_sum_wide = 0
        for span in range(leg_max, min(width, 2 * leg_max) + 1):
            mult = 1 if span == leg_max or span == 2 * leg_max else 2
            span_sum_wide += mult * (width + 1 - span)
        total += 2 * (height + 1 - leg_max) * span_sum_wide
        span_sum_tall = 0
        for span in range(leg_max, min(height, 2 * leg_max) + 1):
            mult = 1 if span == leg_max or span == 2 * leg_max else 2
            span_sum_tall += mult * (height + 1 - span)
        total += 2 * (width + 1 - leg_max) * span_sum_tall
    return total


def self_check():
    assert count_triangles_sum(0, 3) == 0
    assert count_triangles_sum(1, 1) == 4
    assert count_triangles_sum(2, 2) == 28
    assert count_triangles_sum(10000, 10000) == 4168333516670000
    for width in range(8):
        for height in range(width + 1):
            expected = count_triangles_brute_points(width, height)
            assert count_triangles_sum(width, height) == expected
            assert count_triangles_sum(height, width) == expected
    for width, height in [(15, 9), (20, 10), (20, 11), (50, 33), (120, 75), (200, 50)]:
        expected = count_triangles_direct_legs(width, height)
        assert count_triangles_sum(width, height) == expected
        assert count_triangles_sum(height, width) == expected


def parse_int(token):
    stripped = token.lstrip("0")
    return int(stripped) if stripped else 0


def oracle(text):
    tokens = text.split()
    case_count = parse_int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        width = parse_int(tokens[pos])
        height = parse_int(tokens[pos + 1])
        pos += 2
        out.append(str(count_triangles_sum(width, height)))
    return "\n".join(out) + ("\n" if out else "")


def format_pairs(pairs):
    lines = [str(len(pairs))]
    lines.extend(f"{width} {height}" for width, height in pairs)
    return "\n".join(lines) + "\n"


def print_trace():
    for width, height in [(0, 3), (1, 1), (1, 2), (2, 2), (3, 2)]:
        print(f"({width}, {height}):")
        hi, lo = max(width, height), min(width, height)
        total = 0
        for leg_max in range(1, lo + 1):
            wide = 0
            for span in range(leg_max, min(hi, 2 * leg_max) + 1):
                mult = 1 if span == leg_max or span == 2 * leg_max else 2
                wide += mult * (hi + 1 - span)
            tall = 0
            for span in range(leg_max, min(lo, 2 * leg_max) + 1):
                mult = 1 if span == leg_max or span == 2 * leg_max else 2
                tall += mult * (lo + 1 - span)
            add_wide = 2 * (lo + 1 - leg_max) * wide
            add_tall = 2 * (hi + 1 - leg_max) * tall
            total += add_wide + add_tall
            print(f"  k={leg_max}: wide_term={add_wide} tall_term={add_tall} subtotal={total}")
        assert total == count_triangles_sum(width, height)
        print(f"  total={total}")


def build_suite():
    self_check()
    suite = Suite(
        "CT2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n0 3\n1 1\n")

    suite.add("02_tiny", "zero_square", format_pairs([(0, 0)]))
    suite.add("02_tiny", "single_unit", format_pairs([(1, 1)]))
    suite.add("02_tiny", "degenerate_lines", format_pairs([(0, 1), (1, 0), (0, 2), (2, 0), (0, 10000), (10000, 0)]))
    suite.add("02_tiny", "small_rects", format_pairs([(1, 2), (2, 1), (2, 2), (1, 3), (3, 1), (2, 3), (3, 2)]))

    boundary_pairs = [
        (0, 0), (0, 1), (1, 0), (1, 1), (1, 2), (2, 1), (2, 2),
        (0, 9999), (9999, 0), (0, 10000), (10000, 0),
        (1, 9999), (9999, 1), (1, 10000), (10000, 1),
        (2, 10000), (10000, 2),
        (4999, 10000), (5000, 10000), (5001, 10000),
        (10000, 4999), (10000, 5000), (10000, 5001),
        (4999, 9999), (5000, 9999), (9999, 4999), (9999, 5000),
        (9999, 9999), (9999, 10000), (10000, 9999), (10000, 10000),
    ]
    suite.add("03_boundary", "corners_and_midpoints", format_pairs(boundary_pairs))
    suite.add("03_boundary", "single_max", format_pairs([(10000, 10000)]))

    suite.add("04_structured", "diagonal_asc", format_pairs([(k, k) for k in range(0, 1001)]))
    suite.add("04_structured", "diagonal_desc", format_pairs([(k, k) for k in range(1000, -1, -1)]))
    suite.add("04_structured", "all_equal_large", format_pairs([(7777, 7777)] * 500))
    suite.add("04_structured", "alternating_swap", format_pairs([(k, 10000 - k) if k % 2 == 0 else (10000 - k, k) for k in range(0, 1000)]))
    suite.add("04_structured", "ratio_two_to_one", format_pairs([(2 * k, k) for k in range(0, 5001)]))
    suite.add("04_structured", "parity_grid", format_pairs([(x, y) for x in [100, 101, 5000, 5001, 9998, 9999, 10000] for y in [0, 1, 2, 3, 50, 51, 2500, 2501, 4999, 5000, 5001, 9999, 10000]]))

    adv_pairs = []
    for base in range(1, 3001):
        adv_pairs.append((2 * base - 1, base))
        adv_pairs.append((2 * base, base))
        adv_pairs.append((2 * base + 1, base))
    adv_pairs.extend([(10000, y) for y in range(4900, 5100)])
    adv_pairs.extend([(y, 10000) for y in range(4900, 5100)])
    adv_pairs = adv_pairs[:MAX_T]
    suite.add("05_adversarial", "branch_split_band", format_pairs(adv_pairs))
    suite.add("05_adversarial", "narrow_strips", format_pairs([(10000, y) for y in range(0, 500)] + [(y, 10000) for y in range(0, 500)]))

    def make_random(rng, per_seed):
        pairs = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                pairs.append((rng.randint(0, MAX_COORD), rng.randint(0, MAX_COORD)))
            elif mode == 1:
                pairs.append((rng.randint(0, 40), rng.randint(0, 40)))
            elif mode == 2:
                y = rng.randint(0, MAX_COORD // 2)
                x = max(0, min(MAX_COORD, 2 * y + rng.randint(-3, 3)))
                pairs.append((x, y) if rng.randint(0, 1) else (y, x))
            elif mode == 3:
                pairs.append((rng.randint(9000, MAX_COORD), rng.randint(9000, MAX_COORD)))
            else:
                pairs.append((rng.randint(0, 500), rng.randint(5000, MAX_COORD)))
        return format_pairs(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "grid_0_to_20", format_pairs([(x, y) for x in range(21) for y in range(21)]))
    suite.add("07_exhaustive", "grid_0_to_10", format_pairs([(x, y) for x in range(11) for y in range(11)]))

    max_in_pairs = [(10000, 10000 - (i % 1000)) if i % 2 == 0 else (10000 - (i % 1000), 10000) for i in range(MAX_T)]
    suite.add("08_max_input", "full_10k_five_digit", format_pairs(max_in_pairs))

    suite.add("09_max_output", "full_10k_max_answer", format_pairs([(MAX_COORD, MAX_COORD)] * MAX_T))

    suite.add(
        "10_format",
        "crlf_and_blank_lines",
        "4\r\n\r\n  0   3  \r\n\r\n1\t1\r\n   2   2\t\r\n\r\n10000   5000\r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "spaced_columns",
        "   5   \n   0    0   \n  10   20 \n  20   10 \n  19   10 \n  21   10 \n",
        raw=True,
    )

    state_pairs = [(0, 0), (10000, 10000), (1, 1), (10000, 5000), (5000, 10000), (9999, 9999), (0, 10000), (3, 2)] * 500
    suite.add("11_state", "mixed_repeats", format_pairs(state_pairs))
    suite.add("11_state", "zero_after_max", format_pairs([(10000, 10000), (0, 0)] * 1000))

    numeric_pairs = [
        (10000, 10000), (9999, 9999), (10000, 9999), (9999, 10000),
        (9998, 9998), (9997, 9997), (10000, 5000), (10000, 5001),
        (10000, 4999), (9999, 5000), (9999, 4999), (9999, 5001),
        (10000, 1), (1, 10000), (10000, 2), (2, 10000),
        (6553, 6553), (8192, 8192), (8191, 8191), (8192, 4096),
        (8191, 4096), (8192, 4095), (4096, 4096), (4095, 4095),
    ] * 100
    suite.add("12_numeric", "overflow_and_parity_edges", format_pairs(numeric_pairs))

    long_pairs = [
        (5000 + (i * 73) % 5001, 5000 + (i * 137) % 5001)
        for i in range(MAX_T)
    ]
    suite.add("13_long_run", "full_10k_varied_large", format_pairs(long_pairs))

    extreme_cycle = [(10000, 10000), (10000, 9999), (9999, 10000), (9999, 9999)]
    suite.add("14_extreme", "combined_maxima", format_pairs([extreme_cycle[i % 4] for i in range(MAX_T)]))

    suite.add("15_envelope", "no_trailing_newline", "2\n0 3\n1 1", raw=True)
    suite.add("15_envelope", "single_zero_no_newline", "1\n0 0", raw=True)
    suite.add("15_envelope", "single_max_no_newline", "1\n10000 10000", raw=True)
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "\r\n\t00004\r\n\n  00000\t00003 \r\n\r\n00001   00001\r\n 0010000\t0005000 \r\n0009999 0009999",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "huge_leading_zero_tokens",
        f"1\n{'0' * 5000}10000\t{'0' * 5000}1",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Statement asks for independent grid triangle counts per pair with no tree, graph, or recursive structure; solution is a flat closed-form loop.",
    )
    suite.skip(
        "17_memory",
        "Each test case supplies only two integers X and Y in [0, 10000] with no array or grid to store; peak output buffer is about 170 KB.",
    )
    suite.skip(
        "18_precision",
        "All coordinates and triangle counts are exact integers; division by 8 and 24 is exact with zero floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "No hash table, dictionary, or key-based lookup exists in the problem or solution; each pair maps directly to integer arithmetic.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement requires an exact count of isosceles right triangles with no optimization or greedy decision step.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print_trace()
    else:
        build_suite()
