#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def paths_between(px, py, qx, qy):
    dx = qx - px
    dy = qy - py
    if dx < 0 or dy < 0:
        return 0
    return math.comb(dx + dy, dx)


def solve_case(x, y, x1, y1, x2, y2):
    total = paths_between(0, 0, x, y)
    via_b = paths_between(0, 0, x1, y1) * paths_between(x1, y1, x, y)
    via_c = paths_between(0, 0, x2, y2) * paths_between(x2, y2, x, y)
    if (x1, y1) == (x2, y2):
        via_both = via_b
    else:
        via_both = (
            paths_between(0, 0, x1, y1)
            * paths_between(x1, y1, x2, y2)
            * paths_between(x2, y2, x, y)
            + paths_between(0, 0, x2, y2)
            * paths_between(x2, y2, x1, y1)
            * paths_between(x1, y1, x, y)
        )
    return total - via_b - via_c + via_both


def brute_case(x, y, x1, y1, x2, y2):
    memo = {}

    def dfs(cx, cy):
        if cx > x or cy > y:
            return 0
        if (cx, cy) == (x1, y1) or (cx, cy) == (x2, y2):
            return 0
        if (cx, cy) == (x, y):
            return 1
        key = (cx, cy)
        if key not in memo:
            memo[key] = dfs(cx + 1, cy) + dfs(cx, cy + 1)
        return memo[key]

    return dfs(0, 0)


assert solve_case(4, 5, 3, 4, 2, 2) == 32
assert solve_case(3, 3, 2, 1, 1, 2) == 2
assert solve_case(10, 10, 0, 1, 1, 0) == 0
assert solve_case(2, 2, 1, 1, 1, 1) == 2
assert solve_case(4, 5, 3, 4, 2, 2) == brute_case(4, 5, 3, 4, 2, 2)
assert solve_case(3, 3, 1, 1, 1, 1) == brute_case(3, 3, 1, 1, 1, 1)
assert solve_case(3, 4, 0, 2, 2, 0) == brute_case(3, 4, 0, 2, 2, 0)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    pos = 1
    out = []
    for _ in range(case_count):
        x = int(tokens[pos])
        y = int(tokens[pos + 1])
        x1 = int(tokens[pos + 2])
        y1 = int(tokens[pos + 3])
        x2 = int(tokens[pos + 4])
        y2 = int(tokens[pos + 5])
        pos += 6
        out.append(str(solve_case(x, y, x1, y1, x2, y2)))
    return "\n".join(out) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for x, y, x1, y1, x2, y2 in cases:
        lines.append(f"{x} {y}")
        lines.append(f"{x1} {y1}")
        lines.append(f"{x2} {y2}")
    return "\n".join(lines) + "\n"


def random_case(rng, max_coord):
    x = rng.randint(1, max_coord)
    y = rng.randint(1, max_coord)
    x1 = rng.randint(0, x - 1)
    y1 = rng.randint(1, y)
    if rng.random() < 0.08 and x1 >= 1 and y1 < y:
        x2, y2 = x1, y1
    else:
        x2 = rng.randint(1, x)
        y2 = rng.randint(0, y - 1)
    return (x, y, x1, y1, x2, y2)


def make_random_block(rng, count):
    items = []
    for idx in range(count):
        if idx < count // 4:
            items.append(random_case(rng, 4))
        else:
            items.append(random_case(rng, 10))
    return format_cases(items)


def build_suite():
    suite = Suite(
        "CSPATH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=160006,
        max_output_bytes=70000,
    )

    suite.sample("2\n4 5\n3 4\n2 2\n3 3\n2 1\n1 2\n")

    suite.add("02_tiny", "1x1", format_cases([(1, 1, 0, 1, 1, 0)]))
    suite.add("02_tiny", "1x2_all", format_cases([
        (1, 2, 0, 1, 1, 0),
        (1, 2, 0, 2, 1, 0),
        (1, 2, 0, 1, 1, 1),
        (1, 2, 0, 2, 1, 1),
    ]))
    suite.add("02_tiny", "2x1_all", format_cases([
        (2, 1, 0, 1, 1, 0),
        (2, 1, 0, 1, 2, 0),
        (2, 1, 1, 1, 1, 0),
        (2, 1, 1, 1, 2, 0),
    ]))
    suite.add("02_tiny", "2x2_same_block", format_cases([
        (2, 2, 1, 1, 1, 1),
        (2, 2, 0, 1, 1, 0),
        (2, 2, 1, 2, 2, 1),
        (2, 2, 0, 2, 2, 0),
    ]))

    edges_left_bottom = []
    for y1 in range(1, 11):
        for x2 in range(1, 11):
            edges_left_bottom.append((10, 10, 0, y1, x2, 0))
    suite.add("03_boundary", "left_and_bottom", format_cases(edges_left_bottom))

    edges_top_right = []
    for x1 in range(0, 10):
        for y2 in range(0, 10):
            edges_top_right.append((10, 10, x1, 10, 10, y2))
    suite.add("03_boundary", "top_and_right", format_cases(edges_top_right))

    cuts = []
    for x in range(1, 11):
        for y in range(1, 11):
            cuts.append((x, y, 0, 1, 1, 0))
            cuts.append((x, y, x - 1, y, x, y - 1))
    suite.add("03_boundary", "origin_and_dest_cuts", format_cases(cuts))

    corridors = []
    for y in range(1, 11):
        for y1 in range(1, y + 1):
            for y2 in range(0, y):
                corridors.append((1, y, 0, y1, 1, y2))
                corridors.append((y, 1, y2, 1, y1, 0))
    suite.add("03_boundary", "thin_corridors", format_cases(corridors))

    same_pts = []
    for x in range(2, 11):
        for y in range(2, 11):
            for px in range(1, x):
                for py in range(1, y):
                    same_pts.append((x, y, px, py, px, py))
    suite.add("04_structured", "equal_b_and_c", format_cases(same_pts))

    b_before_c = []
    c_before_b = []
    incomp = []
    for x in range(2, 11):
        for y in range(2, 11):
            b_before_c.append((x, y, 0, 1, x, y - 1))
            b_before_c.append((x, y, 1, 1, x - 1, y - 1))
            c_before_b.append((x, y, x - 1, y, 1, 0))
            c_before_b.append((x, y, x - 1, y - 1, 1, 1))
            incomp.append((x, y, 0, y, x, 0))
            incomp.append((x, y, x - 1, 1, 1, y - 1))
    suite.add("04_structured", "b_before_c", format_cases(b_before_c))
    suite.add("04_structured", "c_before_b", format_cases(c_before_b))
    suite.add("04_structured", "incomparable_pairs", format_cases(incomp))

    center_heavy = []
    for x1 in range(2, 8):
        for y1 in range(2, 8):
            center_heavy.append((10, 10, x1, y1, 10 - x1, 10 - y1))
            center_heavy.append((10, 10, x1, y1, x1, y1))
    suite.add("05_adversarial", "center_overlap", format_cases(center_heavy))

    cut_lines = []
    for k in range(1, 10):
        cut_lines.append((10, 10, k, 1, 1, k))
        cut_lines.append((10, 10, k - 1, 10, 10, k - 1))
        cut_lines.append((10, 10, k, k, k, k - 1))
        cut_lines.append((10, 10, k - 1, k, k, k))
    suite.add("05_adversarial", "tight_diagonals", format_cases(cut_lines))

    alternating = []
    for idx in range(500):
        if idx % 2 == 0:
            alternating.append((10, 10, 5, 5, 4, 4))
        else:
            alternating.append((1, 1, 0, 1, 1, 0))
    suite.add("05_adversarial", "alternating_max_min", format_cases(alternating))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    all_12 = []
    for x in range(1, 3):
        for y in range(1, 3):
            for x1 in range(0, x):
                for y1 in range(1, y + 1):
                    for x2 in range(1, x + 1):
                        for y2 in range(0, y):
                            all_12.append((x, y, x1, y1, x2, y2))
    suite.add("07_exhaustive", "grids_up_to_2x2", format_cases(all_12))

    all_3x3 = []
    for x1 in range(0, 3):
        for y1 in range(1, 4):
            for x2 in range(1, 4):
                for y2 in range(0, 3):
                    all_3x3.append((3, 3, x1, y1, x2, y2))
    suite.add("07_exhaustive", "all_3x3_pairs", format_cases(all_3x3))

    all_rect3 = []
    for x, y in ((3, 1), (1, 3), (3, 2), (2, 3)):
        for x1 in range(0, x):
            for y1 in range(1, y + 1):
                for x2 in range(1, x + 1):
                    for y2 in range(0, y):
                        all_rect3.append((x, y, x1, y1, x2, y2))
    suite.add("07_exhaustive", "all_rect_max3", format_cases(all_rect3))

    max_in = [(10, 10, 9, 10, 10, 9)] * 10000
    suite.add("08_max_input", "all_10_10_9_10_10_9", format_cases(max_in))

    max_in_mixed = []
    for idx in range(10000):
        x1 = idx % 10
        y1 = (idx // 10) % 10 + 1
        x2 = (idx // 100) % 10 + 1
        y2 = (idx // 1000) % 10
        max_in_mixed.append((10, 10, x1, y1, x2, y2))
    suite.add("08_max_input", "all_10x10_sweep", format_cases(max_in_mixed))

    max_out = [(10, 10, 0, 10, 10, 0)] * 10000
    suite.add("09_max_output", "all_184754", format_cases(max_out))

    suite.add("10_format", "blank_lines", "\n\n2\n\n4 5\n\n3 4\n2 2\n\n3 3\n2 1\n1 2\n\n")
    suite.add("10_format", "extra_spaces", "  2  \n  4   5  \n3\t4\n 2  2 \n3  3\n  2 1\n1   2\n")
    suite.add("10_format", "crlf", "2\r\n4 5\r\n3 4\r\n2 2\r\n3 3\r\n2 1\r\n1 2\r\n", raw=True)
    suite.add("10_format", "single_line_stream", "3 4 5 3 4 2 2 3 3 2 1 1 2 10 10 0 10 10 0\n")

    suite.add("11_state", "big_small_big", format_cases(
        [(10, 10, 0, 10, 10, 0), (1, 1, 0, 1, 1, 0), (10, 10, 0, 10, 10, 0)] * 300
    ))
    suite.add("11_state", "zero_then_max", format_cases(
        [(10, 10, 0, 1, 1, 0), (10, 10, 0, 10, 10, 0)] * 500
    ))
    decreasing = []
    for _ in range(100):
        for s in range(10, 0, -1):
            if s == 1:
                decreasing.append((1, 1, 0, 1, 1, 0))
            else:
                decreasing.append((s, s, 0, s, s, 0))
    suite.add("11_state", "decreasing_sizes", format_cases(decreasing))

    suite.add("12_numeric", "near_max_counts", format_cases([
        (10, 10, 0, 10, 10, 0),
        (10, 10, 0, 10, 10, 1),
        (10, 10, 1, 10, 10, 0),
        (10, 10, 0, 9, 9, 0),
        (10, 9, 0, 9, 10, 0),
        (9, 10, 0, 10, 9, 0),
        (9, 9, 0, 9, 9, 0),
    ]))
    suite.add("12_numeric", "zero_cancellations", format_cases([
        (k, k, 0, 1, 1, 0) for k in range(1, 11)
    ] + [
        (k, k, k - 1, k, k, k - 1) for k in range(1, 11)
    ]))
    suite.add("12_numeric", "heavy_inclusion_exclusion", format_cases([
        (10, 10, 1, 1, 1, 2),
        (10, 10, 1, 1, 2, 1),
        (10, 10, 5, 5, 5, 6),
        (10, 10, 5, 5, 6, 5),
        (10, 10, 4, 5, 5, 4),
        (10, 10, 9, 8, 8, 9),
    ]))

    long_sweep = []
    for idx in range(10000):
        x1 = (idx * 3) % 10
        y1 = (idx * 7) % 10 + 1
        x2 = (idx * 11) % 10 + 1
        y2 = (idx * 13) % 10
        long_sweep.append((10, 10, x1, y1, x2, y2))
    suite.add("13_long_run", "max_t_10x10_varied", format_cases(long_sweep))

    long_same = [(10, 10, 5, 5, 5, 5)] * 10000
    suite.add("13_long_run", "max_t_10x10_same_bc", format_cases(long_same))

    extreme = []
    for idx in range(10000):
        mode = idx % 5
        if mode == 0:
            extreme.append((10, 10, 0, 10, 10, 0))
        elif mode == 1:
            extreme.append((10, 10, 0, 1, 1, 0))
        elif mode == 2:
            extreme.append((10, 10, 5, 5, 5, 5))
        elif mode == 3:
            extreme.append((10, 10, 9, 10, 10, 9))
        else:
            extreme.append((10, 10, 3, 4, 6, 7))
    suite.add("14_extreme", "combined_10x10_max_t", format_cases(extreme))

    suite.add("15_envelope", "no_trailing_newline", "2\n4 5\n3 4\n2 2\n3 3\n2 1\n1 2", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n04 05\n03 04\n02 02\n003 003\n00 01\n01 00\n010 010\n000 010\n010 000\n")
    suite.add("15_envelope", "tabs_and_trailing_spaces", "2\t \n4\t5   \n3\t4\t\n2\t2 \n3 3\t\n2\t1  \n1\t2\t \n\n  \n")
    suite.add("15_envelope", "crlf_no_eof_newline", "2\r\n4 5\r\n3 4\r\n2 2\r\n10 10\r\n0 10\r\n10 0", raw=True)

    suite.skip(
        "16_recursion",
        "CSPATH is a fixed 10x10 grid DP using iterative loops with no recursive tree or graph traversal in the statement.",
    )
    suite.skip(
        "17_memory",
        "CSPATH bounds x,y<=10 and streams T<=10000 independent cases into a fixed 12x12 integer table with no large allocation.",
    )
    suite.skip(
        "18_precision",
        "CSPATH counts exact integer shortest paths up to C(20,10)=184756 with no floating-point values or rounding in the statement.",
    )
    suite.skip(
        "19_collision",
        "CSPATH only reads bounded integer coordinates x,y<=10 per case and uses no hash table, map, or arbitrary string keys.",
    )
    suite.skip(
        "20_heuristic_trap",
        "CSPATH asks for an exact shortest-path count on a grid rather than an optimization choice, so no greedy heuristic applies.",
    )

    report = suite.write()
    print(
        f"wrote CSPATH suite: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
