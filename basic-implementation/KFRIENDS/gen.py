#!/usr/bin/env python3
from collections import Counter
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

HALF_MOVES = ((1, 2), (1, -2), (2, 1), (2, -1))
FULL_MOVES = (
    (2, 1), (2, -1), (1, 2), (1, -2),
    (-2, 1), (-2, -1), (-1, 2), (-1, -2),
)
SAMPLE_INPUT = "2\n3\n1 1\n2 3\n3 2\n4\n1 1\n2 3\n2 1\n1 3\n"
MAX_COORD = 100
MAX_CASES = 10


def compute_max_degree(points):
    occupied = set(points)
    edges = []
    for x, y in occupied:
        for dx, dy in HALF_MOVES:
            neighbor = (x + dx, y + dy)
            if neighbor in occupied:
                assert ((x + y) & 1) != ((neighbor[0] + neighbor[1]) & 1)
                edges.append(((x, y), neighbor))
    if not edges:
        return 0
    incidence = Counter()
    for first, second in edges:
        incidence[first] += 1
        incidence[second] += 1
    return max(incidence.values())


def bipartite_edge_color_count(points):
    occupied = set(points)
    edges = []
    for x, y in sorted(occupied):
        for dx, dy in HALF_MOVES:
            neighbor = (x + dx, y + dy)
            if neighbor in occupied:
                edges.append(((x, y), neighbor))
    if not edges:
        return 0
    left_colors = {}
    right_colors = {}
    color_limit = 0
    for first, second in edges:
        if (first[0] + first[1]) % 2 == 0:
            left_node, right_node = first, second
        else:
            left_node, right_node = second, first
        left_used = left_colors.setdefault(left_node, {})
        right_used = right_colors.setdefault(right_node, {})
        chosen = 0
        while chosen in left_used or chosen in right_used:
            chosen += 1
        if chosen >= color_limit:
            first_left = 0
            while first_left in left_used:
                first_left += 1
            first_right = 0
            while first_right in right_used:
                first_right += 1
            if first_left < color_limit and first_right < color_limit:
                curr_node = right_node
                curr_side_is_right = True
                curr_color = first_left
                other_color = first_right
                while True:
                    table = right_colors.setdefault(curr_node, {}) if curr_side_is_right else left_colors.setdefault(curr_node, {})
                    if curr_color not in table:
                        break
                    next_node = table.pop(curr_color)
                    next_table = left_colors.setdefault(next_node, {}) if curr_side_is_right else right_colors.setdefault(next_node, {})
                    next_table.pop(curr_color, None)
                    table[other_color] = next_node
                    next_table[other_color] = curr_node
                    curr_node = next_node
                    curr_side_is_right = not curr_side_is_right
                    curr_color, other_color = other_color, curr_color
                chosen = first_left
            else:
                color_limit = chosen + 1
        left_used[chosen] = right_node
        right_used[chosen] = left_node
    used_colors = set()
    for table in left_colors.values():
        used_colors.update(table.keys())
    return len(used_colors)


def oracle(text):
    tokens = [int(item) for item in text.split()]
    if not tokens:
        return ""
    case_count = tokens[0]
    cursor = 1
    lines = []
    for _ in range(case_count):
        knight_count = tokens[cursor]
        cursor += 1
        points = []
        for _ in range(knight_count):
            row = tokens[cursor]
            col = tokens[cursor + 1]
            cursor += 2
            points.append((row, col))
        lines.append(str(compute_max_degree(points)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_suite(cases, line_end="\n", trailing_newline=True):
    parts = [str(len(cases))]
    for points in cases:
        parts.append(str(len(points)))
        for row, col in points:
            parts.append(f"{row} {col}")
    body = line_end.join(parts)
    if trailing_newline:
        body += line_end
    return body


def full_board(mode="row_major", seed=0):
    if mode == "row_major":
        return [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1)]
    if mode == "col_major":
        return [(r, c) for c in range(1, MAX_COORD + 1) for r in range(1, MAX_COORD + 1)]
    if mode == "reverse":
        return [(r, c) for r in range(MAX_COORD, 0, -1) for c in range(MAX_COORD, 0, -1)]
    if mode == "even_then_odd":
        evens = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 2 == 0]
        odds = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 2 == 1]
        return evens + odds
    if mode == "odd_then_even":
        evens = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 2 == 0]
        odds = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 2 == 1]
        return odds + evens
    if mode == "spiral":
        points = []
        top, bottom, left, right = 1, MAX_COORD, 1, MAX_COORD
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                points.append((top, c))
            top += 1
            for r in range(top, bottom + 1):
                points.append((r, right))
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    points.append((bottom, c))
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    points.append((r, left))
                left += 1
        return points
    if mode == "diagonal_bands":
        return sorted(
            ((r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1)),
            key=lambda p: (p[0] + p[1], p[0], p[1]),
        )
    if mode == "shuffled":
        points = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1)]
        rng = random.Random(seed)
        rng.shuffle(points)
        return points
    raise ValueError(mode)


def star_points(center_r, center_c, count=8):
    neighbors = []
    for dr, dc in FULL_MOVES:
        nr, nc = center_r + dr, center_c + dc
        if 1 <= nr <= MAX_COORD and 1 <= nc <= MAX_COORD:
            neighbors.append((nr, nc))
    return [(center_r, center_c)] + neighbors[:count]


def make_random_block(rng, per_seed):
    cases = []
    total_knights = 0
    for case_idx in range(MAX_CASES):
        remaining = max(0, per_seed - total_knights)
        choice = rng.randint(0, 5)
        if choice == 0:
            side = rng.randint(3, 12)
            base_r = rng.randint(1, MAX_COORD - side + 1)
            base_c = rng.randint(1, MAX_COORD - side + 1)
            pool = [(base_r + r, base_c + c) for r in range(side) for c in range(side)]
            count = rng.randint(0, min(len(pool), max(10, remaining)))
            points = rng.sample(pool, count)
        elif choice == 1:
            count = rng.randint(0, min(80, max(20, remaining)))
            chosen = set()
            while len(chosen) < count:
                chosen.add((rng.randint(1, MAX_COORD), rng.randint(1, MAX_COORD)))
            points = list(chosen)
        elif choice == 2:
            count = rng.randint(10, 60)
            base_r = rng.randint(1, MAX_COORD - 9)
            base_c = rng.randint(1, MAX_COORD - 9)
            pool = [(base_r + r, base_c + c) for r in range(10) for c in range(10)]
            points = rng.sample(pool, count)
        elif choice == 3 and case_idx == 0:
            count = rng.randint(150, 400)
            chosen = set()
            while len(chosen) < count:
                chosen.add((rng.randint(1, 30), rng.randint(1, 30)))
            points = list(chosen)
        else:
            count = rng.randint(0, 25)
            chosen = set()
            while len(chosen) < count:
                chosen.add((rng.randint(1, 8), rng.randint(1, 8)))
            points = list(chosen)
        total_knights += len(points)
        cases.append(points)
    return format_suite(cases)


def main():
    assert bipartite_edge_color_count([(1, 1), (2, 3), (3, 2)]) == 2
    assert bipartite_edge_color_count([(1, 1), (2, 3), (2, 1), (1, 3)]) == 1
    assert bipartite_edge_color_count(star_points(50, 50, 8)) == 8
    assert bipartite_edge_color_count([(2, 2), (3, 4), (5, 3), (4, 1)]) == 2

    max_board = full_board("row_major")
    max_input_bytes = len(format_suite([max_board] * MAX_CASES).encode("utf-8"))
    max_output_bytes = MAX_CASES * 2

    suite = Suite(
        "KFRIENDS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_knights", format_suite([[]]))
    suite.add("02_tiny", "many_zeros", format_suite([[] for _ in range(10)]))
    suite.add("02_tiny", "single_corner", format_suite([[(1, 1)]]))
    suite.add("02_tiny", "single_center", format_suite([[(50, 50)]]))
    suite.add("02_tiny", "two_adjacent", format_suite([[(1, 1), (1, 2)]]))
    suite.add("02_tiny", "two_knight_move", format_suite([[(1, 1), (2, 3)]]))
    suite.add("02_tiny", "two_diagonal", format_suite([[(1, 1), (2, 2)]]))

    suite.add("03_boundary", "all_corners", format_suite([[(1, 1), (1, 100), (100, 1), (100, 100)]]))
    suite.add("03_boundary", "corner_degrees", format_suite([
        star_points(1, 1, 8),
        star_points(1, 100, 8),
        star_points(100, 1, 8),
        star_points(100, 100, 8),
    ]))
    suite.add("03_boundary", "edge_degrees", format_suite([
        star_points(1, 2, 8),
        star_points(2, 2, 8),
        star_points(1, 50, 8),
        star_points(2, 50, 8),
        star_points(99, 99, 8),
        star_points(100, 99, 8),
    ]))
    suite.add("03_boundary", "full_star_center", format_suite([star_points(50, 50, 8)]))
    suite.add("03_boundary", "full_star_near_corner", format_suite([star_points(3, 3, 8), star_points(98, 98, 8)]))
    suite.add("03_boundary", "single_full_board", format_suite([max_board]))

    even_board = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 2 == 0]
    odd_board = [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 2 == 1]
    suite.add("04_structured", "even_checkerboard", format_suite([even_board]))
    suite.add("04_structured", "odd_checkerboard", format_suite([odd_board]))
    suite.add("04_structured", "single_row_and_col", format_suite([
        [(1, c) for c in range(1, MAX_COORD + 1)],
        [(r, 1) for r in range(1, MAX_COORD + 1)],
    ]))
    suite.add("04_structured", "diagonals", format_suite([
        [(i, i) for i in range(1, MAX_COORD + 1)],
        [(i, MAX_COORD + 1 - i) for i in range(1, MAX_COORD + 1)],
    ]))
    suite.add("04_structured", "disjoint_pairs", format_suite([
        [(r, 1) for r in range(1, 101, 4)] + [(r + 1, 3) for r in range(1, 101, 4)],
    ]))
    suite.add("04_structured", "small_squares", format_suite([
        [(r, c) for r in range(1, s + 1) for c in range(1, s + 1)]
        for s in range(1, 9)
    ]))

    star_last = star_points(50, 50, 8)[1:] + [(50, 50)]
    star_first = star_points(40, 40, 8)
    multi_stars = []
    for k in range(1, 9):
        multi_stars.append(star_points(10 * k, 10 * k, k))
    suite.add("05_adversarial", "star_center_last", format_suite([star_last]))
    suite.add("05_adversarial", "star_center_first", format_suite([star_first]))
    suite.add("05_adversarial", "stars_1_to_8", format_suite(multi_stars))
    suite.add("05_adversarial", "even_then_odd_full", format_suite([full_board("even_then_odd")]))
    suite.add("05_adversarial", "deg8_then_zero_then_deg1", format_suite([
        star_points(50, 50, 8),
        [],
        [(10, 10), (11, 12)],
        star_points(3, 3, 7),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    subsets_3x3 = []
    cells_3x3 = [(r, c) for r in range(1, 4) for c in range(1, 4)]
    for mask in range(1 << 9):
        points = [cells_3x3[bit] for bit in range(9) if (mask >> bit) & 1]
        subsets_3x3.append(points)
    suite.add("07_exhaustive", "all_3x3_subsets", format_suite(subsets_3x3))

    subsets_star = []
    neighbors = [(50 + dr, 50 + dc) for dr, dc in FULL_MOVES]
    for mask in range(1 << 8):
        points = [(50, 50)] + [neighbors[bit] for bit in range(8) if (mask >> bit) & 1]
        subsets_star.append(points)
    suite.add("07_exhaustive", "all_center_star_subsets", format_suite(subsets_star))

    suite.add("08_max_input", "ten_full_row_major", format_suite([full_board("row_major")] * MAX_CASES))
    suite.add("09_max_output", "ten_full_col_major", format_suite([full_board("col_major")] * MAX_CASES))

    format_text = (
        "\n\n  3  \n\n"
        "  3\t\n"
        "1   1\n"
        "\t2\t3  \n"
        "  3 2\n\n"
        "0\n\n"
        "4\n"
        "  1 1  \n"
        "2\t3\n"
        "  2\t1\n"
        "1   3\n\n"
    )
    suite.add("10_format", "spaces_tabs_blanks", format_text, raw=True, expected="2\n0\n1\n")

    suite.add("11_state", "mixed_deg_reset", format_suite([
        star_points(50, 50, 8),
        [(1, 1)],
        [],
        star_points(10, 10, 3),
        [(20, 20), (21, 22)],
        star_points(80, 80, 6),
        [],
        even_board[:500],
        star_points(4, 4, 8),
        [(100, 100)],
    ]))

    suite.add("12_numeric", "coord_extremes", format_suite([
        [(1, 1), (2, 3), (100, 100), (99, 98), (1, 100), (2, 98), (100, 1), (99, 3)],
        [(100, 100), (98, 99), (99, 98), (1, 1), (3, 2), (2, 3)],
        [],
        max_board[:100],
    ]))

    suite.add("13_long_run", "ten_full_odd_then_even", format_suite([full_board("odd_then_even")] * MAX_CASES))

    extreme_cases = [full_board("shuffled", seed=9900 + i) for i in range(MAX_CASES)]
    suite.add("14_extreme", "ten_full_shuffled", format_suite(extreme_cases))

    suite.add(
        "15_envelope",
        "no_trailing_nl",
        format_suite([star_points(50, 50, 8), [(1, 1), (2, 3)]], trailing_newline=False),
        raw=True,
        expected="8\n1\n",
    )
    suite.add(
        "15_envelope",
        "crlf_and_leading_zeros",
        "02\r\n0003\r\n001 001\r\n02 003\r\n00003 00002\r\n\r\n0000\r\n",
        raw=True,
        expected="2\n0\n",
    )
    suite.add(
        "15_envelope",
        "trailing_spaces_tabs",
        "2 \t \n 4\t\n1\t1 \n2 3\t\n2 1 \n1\t3\t\n\t \n1\n50\t50\n",
        raw=True,
        expected="1\n0\n",
    )

    suite.skip(
        "16_recursion",
        "The knight graph is bipartite by coordinate parity and maximum degree is computed iteratively without recursion or traversal.",
    )

    suite.add("17_memory", "ten_full_spiral", format_suite([full_board("spiral")] * MAX_CASES))

    suite.skip(
        "18_precision",
        "All inputs are integer grid coordinates in 1..100 and the output is an exact integer count in 0..8 with no floating-point math.",
    )

    clustered = full_board("diagonal_bands")
    suite.add("19_collision", "clustered_diagonals", format_suite([
        clustered,
        [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r * 31 + c) % 4 == 0],
        [(r, c) for r in range(1, MAX_COORD + 1) for c in range(1, MAX_COORD + 1) if (r + c) % 16 == 0],
    ]))

    suite.add("20_heuristic_trap", "even_cycles_and_vizing", format_suite([
        [(2, 2), (3, 4), (5, 3), (4, 1)],
        [(10, 10), (11, 12), (13, 11), (12, 9), (14, 10), (15, 12), (13, 13)],
        [(r, c) for r in range(1, 5) for c in range(1, 5)],
        [(r, c) for r in range(1, 6) for c in range(1, 6)],
        star_points(50, 50, 8) + [(52, 53), (54, 52)],
    ]))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"{report['random_seed_count']} seeds, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
