#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_VERTICES = 500
MAX_COORD = 3000
MAX_INPUT_BYTES = 9984
MAX_OUTPUT_BYTES = 4

SAMPLE_1 = (
    "16 3 0 8 0 8 1 12 1 12 3 10 3 10 5 9 5 9 12 6 12 6 8 5 8 5 10 0 10 0 6 3 6\n"
    "16 1 0 2 0 2 1 3 1 3 2 12 2 12 4 7 4 7 6 9 6 9 9 6 9 6 8 0 8 0 3 1 3\n"
)
SAMPLE_2 = (
    "10 3 0 4 0 4 2 1 2 1 3 2 3 2 4 0 4 0 1 3 1\n"
    "10 0 0 4 0 4 3 5 3 5 6 3 6 3 2 1 2 1 4 0 4\n"
)


def parse_polygons(text):
    tokens = [int(tok) for tok in text.split()]
    first_count = tokens[0]
    pos = 1
    first_pts = [(tokens[pos + 2 * i], tokens[pos + 2 * i + 1]) for i in range(first_count)]
    pos += 2 * first_count
    second_count = tokens[pos]
    pos += 1
    second_pts = [(tokens[pos + 2 * i], tokens[pos + 2 * i + 1]) for i in range(second_count)]
    return first_pts, second_pts


def rasterize_permutomino(pts):
    xs = sorted({x for x, _ in pts})
    ys = sorted({y for _, y in pts})
    assert len(xs) == len(ys) and len(xs) * 2 == len(pts)
    x_map = {x: idx for idx, x in enumerate(xs)}
    y_map = {y: idx for idx, y in enumerate(ys)}
    comp = [(x_map[x], y_map[y]) for x, y in pts]
    side = len(xs) - 1
    vertical_edges = []
    count = len(comp)
    for i in range(count):
        x1, y1 = comp[i]
        x2, y2 = comp[(i + 1) % count]
        if x1 == x2:
            vertical_edges.append((x1, min(y1, y2), max(y1, y2)))
    grid = []
    for row in range(side):
        crossings = sorted(x for x, lo, hi in vertical_edges if lo <= row < hi)
        cells = [0] * side
        for idx in range(0, len(crossings), 2):
            for col in range(crossings[idx], crossings[idx + 1]):
                cells[col] = 1
        grid.append(tuple(cells))
    return tuple(grid)


def rotate_grid_cw(grid):
    side = len(grid)
    rotated = []
    for new_row in range(side):
        src_col = side - 1 - new_row
        rotated.append(tuple(grid[src_row][src_col] for src_row in range(side)))
    return tuple(rotated)


def oracle(text):
    first_pts, second_pts = parse_polygons(text)
    if len(first_pts) != len(second_pts):
        return "no\n"
    first_grid = rasterize_permutomino(first_pts)
    cur_grid = rasterize_permutomino(second_pts)
    for _ in range(4):
        if cur_grid == first_grid:
            return "yes\n"
        cur_grid = rotate_grid_cw(cur_grid)
    return "no\n"


def canonical_shift(pts):
    start = min(range(len(pts)), key=lambda i: (pts[i][1], pts[i][0]))
    return pts[start:] + pts[:start]


def rotate_points_cw(pts, turns=1):
    cur = list(pts)
    side = len(pts) // 2 - 1
    for _ in range(turns % 4):
        cur = [(y, side - x) for x, y in cur]
    return canonical_shift(cur)


def reflect_points_x(pts):
    side = len(pts) // 2 - 1
    flipped = [(side - x, y) for x, y in pts]
    flipped.reverse()
    return canonical_shift(flipped)


def signed_area2(pts):
    total = 0
    count = len(pts)
    for i in range(count):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % count]
        total += x1 * y2 - x2 * y1
    return total


def validate_polygon(pts, check_intersections=True):
    count = len(pts)
    assert count % 2 == 0 and 4 <= count <= MAX_VERTICES
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    assert min(xs) == 0 and min(ys) == 0
    assert max(xs) <= MAX_COORD and max(ys) <= MAX_COORD
    assert len(set(xs)) == count // 2
    assert len(set(ys)) == count // 2
    start = min(range(count), key=lambda i: (pts[i][1], pts[i][0]))
    assert start == 0
    assert pts[0][1] == pts[1][1] and pts[0][0] < pts[1][0]
    for i in range(count):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % count]
        if i % 2 == 0:
            assert y1 == y2 and x1 != x2
        else:
            assert x1 == x2 and y1 != y2
    assert signed_area2(pts) > 0
    if check_intersections and count <= 60:
        edges = [(pts[i], pts[(i + 1) % count]) for i in range(count)]
        for i in range(count):
            (ax1, ay1), (ax2, ay2) = edges[i]
            ah = ay1 == ay2
            for j in range(i + 1, count):
                if j == i + 1 or (i == 0 and j == count - 1):
                    continue
                (bx1, by1), (bx2, by2) = edges[j]
                bh = by1 == by2
                if ah and not bh:
                    if min(ax1, ax2) <= bx1 <= max(ax1, ax2) and min(by1, by2) <= ay1 <= max(by1, by2):
                        raise AssertionError("edge crossing")
                elif not ah and bh:
                    if min(bx1, bx2) <= ax1 <= max(bx1, bx2) and min(ay1, ay2) <= by1 <= max(ay1, ay2):
                        raise AssertionError("edge crossing")


def expand_corner(pts, corner_idx):
    count = len(pts)
    prev_x, prev_y = pts[(corner_idx - 1) % count]
    cur_x, cur_y = pts[corner_idx]
    next_x, next_y = pts[(corner_idx + 1) % count]
    if prev_y == cur_y:
        hx, vy = prev_x, next_y
        horiz_first = True
    else:
        hx, vy = next_x, prev_y
        horiz_first = False
    x_shift = cur_x + (1 if hx > cur_x else 0)
    y_shift = cur_y + (1 if vy > cur_y else 0)
    new_x = cur_x + (1 if hx > cur_x else 0)
    old_x = cur_x + (0 if hx > cur_x else 1)
    new_y = cur_y + (1 if vy > cur_y else 0)
    old_y = cur_y + (0 if vy > cur_y else 1)
    out = []
    for i, (x, y) in enumerate(pts):
        nx = x + (1 if x >= x_shift else 0)
        ny = y + (1 if y >= y_shift else 0)
        if i == corner_idx:
            if horiz_first:
                out.append((new_x, old_y))
                out.append((new_x, new_y))
                out.append((old_x, new_y))
            else:
                out.append((old_x, new_y))
                out.append((new_x, new_y))
                out.append((new_x, old_y))
        else:
            out.append((nx, ny))
    return canonical_shift(out)


def unit_square():
    return [(0, 0), (1, 0), (1, 1), (0, 1)]


def build_random_permutomino(order, rng):
    pts = unit_square()
    while len(pts) // 2 < order:
        idx = rng.randrange(len(pts))
        pts = expand_corner(pts, idx)
    return pts


def build_staircase(order):
    pts = unit_square()
    while len(pts) // 2 < order:
        target = max(range(len(pts)), key=lambda i: (pts[i][0] + pts[i][1], pts[i][0]))
        pts = expand_corner(pts, target)
    return pts


def build_zigzag(order):
    pts = unit_square()
    step = 0
    while len(pts) // 2 < order:
        if step % 2 == 0:
            target = min(range(len(pts)), key=lambda i: (pts[i][1], pts[i][0]))
        else:
            target = max(range(len(pts)), key=lambda i: (pts[i][1], pts[i][0]))
        pts = expand_corner(pts, target)
        step += 1
    return pts


def build_comb(order):
    pts = unit_square()
    step = 0
    while len(pts) // 2 < order:
        if step % 3 == 0:
            target = len(pts) // 2
        elif step % 3 == 1:
            target = 1
        else:
            target = len(pts) - 1
        pts = expand_corner(pts, target)
        step += 1
    return pts


def build_spiral_like(order):
    pts = [(0, 0), (1, 0), (1, 1), (0, 1)]
    step = 0
    while len(pts) // 2 < order:
        target = (step * 2 + 1) % len(pts)
        pts = expand_corner(pts, target)
        step += 1
    return pts


def build_pinwheel(order):
    pts = [(0, 0), (2, 0), (2, 1), (3, 1), (3, 3), (1, 3), (1, 2), (0, 2)]
    if order <= 4:
        return pts
    while len(pts) // 2 < order:
        pts = expand_corner(pts, 0)
    return pts


def compress_points(pts):
    xs = sorted({x for x, _ in pts})
    ys = sorted({y for _, y in pts})
    x_map = {x: idx for idx, x in enumerate(xs)}
    y_map = {y: idx for idx, y in enumerate(ys)}
    return canonical_shift([(x_map[x], y_map[y]) for x, y in pts])


def build_chiral(order, seed=1):
    rng = random.Random(seed)
    for _ in range(200):
        cand = build_random_permutomino(order, rng)
        if oracle(format_pair(cand, reflect_points_x(cand))) == "no\n":
            return cand
    raise AssertionError(f"failed to build chiral permutomino of order {order}")


def stretch_coords(pts, x_vals, y_vals):
    assert len(x_vals) == len(pts) // 2 and len(y_vals) == len(pts) // 2
    assert x_vals[0] == 0 and y_vals[0] == 0
    assert x_vals[-1] <= MAX_COORD and y_vals[-1] <= MAX_COORD
    return [(x_vals[x], y_vals[y]) for x, y in pts]


def tight_vals(order):
    return list(range(order))


def max_width_vals(order):
    if order == 1:
        return [0]
    start = MAX_COORD - (order - 2)
    return [0] + list(range(start, MAX_COORD + 1))


def random_vals(order, rng, max_limit=MAX_COORD):
    if order == max_limit + 1:
        return list(range(order))
    chosen = rng.sample(range(1, max_limit + 1), order - 1)
    chosen.sort()
    return [0] + chosen


def even_spread_vals(order, max_limit=MAX_COORD):
    if order == 1:
        return [0]
    step = max_limit // (order - 1)
    vals = [i * step for i in range(order)]
    vals[-1] = max_limit
    return vals


def skewed_vals(order):
    vals = list(range(order - 1))
    vals.append(MAX_COORD)
    return vals


def format_line(pts):
    parts = [str(len(pts))]
    for x, y in pts:
        parts.append(str(x))
        parts.append(str(y))
    return " ".join(parts)


def format_pair(first_pts, second_pts):
    validate_polygon(first_pts)
    validate_polygon(second_pts)
    return f"{format_line(first_pts)}\n{format_line(second_pts)}\n"


def enumerate_permutominos_order3():
    base = unit_square()
    seen = {}
    for idx in range(len(base)):
        cand = expand_corner(base, idx)
        seen[tuple(cand)] = cand
    return [seen[key] for key in sorted(seen)]


def build_not_equivalent_same_order(pts, rng):
    order = len(pts) // 2
    reflected = reflect_points_x(pts)
    if oracle(format_pair(pts, reflected)) == "no\n":
        return reflected
    for _ in range(16):
        cand = build_random_permutomino(order, rng)
        if oracle(format_pair(pts, cand)) == "no\n":
            return cand
    return build_staircase(order)


def make_random_pair(rng, per_seed):
    last_text = ""
    for _ in range(per_seed):
        order = rng.choice([2, 3, 4, 5, 6, 8, 12, 20, 40, 80, 150, 250])
        mode = rng.randrange(5)
        if mode == 0:
            base = build_random_permutomino(order, rng)
            turns = rng.randrange(4)
            other = rotate_points_cw(base, turns)
        elif mode == 1:
            base = build_random_permutomino(order, rng)
            other = build_not_equivalent_same_order(base, rng)
        elif mode == 2:
            order = max(3, order)
            base = build_random_permutomino(order, rng)
            other = reflect_points_x(base)
        elif mode == 3:
            other_order = order + rng.choice([-1, 1])
            other_order = max(2, min(250, other_order))
            if other_order == order:
                other_order = 3 if order == 2 else order - 1
            base = build_random_permutomino(order, rng)
            other = build_random_permutomino(other_order, rng)
        else:
            order = min(order, 25)
            base = build_random_permutomino(order, rng)
            other = rotate_points_cw(base, rng.randrange(4))
        last_text = format_pair(
            stretch_coords(base, random_vals(len(base) // 2, rng), random_vals(len(base) // 2, rng)),
            stretch_coords(other, random_vals(len(other) // 2, rng), random_vals(len(other) // 2, rng)),
        )
    return last_text


def self_check_oracle():
    assert oracle(SAMPLE_1) == "yes\n"
    assert oracle(SAMPLE_2) == "no\n"
    order3 = enumerate_permutominos_order3()
    assert len(order3) == 4
    assert oracle(format_pair(order3[0], rotate_points_cw(order3[0], 1))) == "yes\n"
    assert oracle(format_pair(order3[0], rotate_points_cw(order3[0], 2))) == "yes\n"
    assert oracle(format_pair(order3[0], rotate_points_cw(order3[0], 3))) == "yes\n"
    assert oracle(format_pair(order3[0], reflect_points_x(order3[0]))) == "yes\n"
    sample1_first, _ = parse_polygons(SAMPLE_1)
    sample1_comp = compress_points(sample1_first)
    assert oracle(format_pair(sample1_comp, reflect_points_x(sample1_comp))) == "no\n"
    assert oracle(format_pair(unit_square(), order3[0])) == "no\n"


def build_suite():
    self_check_oracle()
    suite = Suite(
        "SWERC14G",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_1)
    suite.add("01_sample", "sample2", SAMPLE_2)

    sq = unit_square()
    l3 = enumerate_permutominos_order3()[0]
    suite.add("02_tiny", "square_tight", format_pair(sq, sq))
    suite.add(
        "02_tiny",
        "square_stretched",
        format_pair(sq, stretch_coords(sq, [0, 3000], [0, 3000])),
    )
    suite.add("02_tiny", "diff_count_4_6", format_pair(sq, l3))
    suite.add("02_tiny", "diff_count_6_4", format_pair(l3, sq))
    for turns in range(4):
        suite.add(
            "02_tiny",
            f"l_rot{turns}",
            format_pair(
                stretch_coords(l3, [0, 1, 3], [0, 2, 4]),
                stretch_coords(rotate_points_cw(l3, turns), [0, 2, 5], [0, 1, 3]),
            ),
        )

    max_order = MAX_VERTICES // 2
    max_poly = build_spiral_like(max_order)
    near_max_poly = build_spiral_like(max_order - 1)
    suite.add(
        "03_boundary",
        "square_max_coord",
        format_pair(
            stretch_coords(sq, [0, 3000], [0, 1]),
            stretch_coords(sq, [0, 1], [0, 3000]),
        ),
    )
    suite.add(
        "03_boundary",
        "max_vertices_match",
        format_pair(
            stretch_coords(max_poly, tight_vals(max_order), tight_vals(max_order)),
            stretch_coords(
                rotate_points_cw(max_poly, 2),
                even_spread_vals(max_order),
                even_spread_vals(max_order),
            ),
        ),
    )
    suite.add(
        "03_boundary",
        "vertices_498_vs_500",
        format_pair(near_max_poly, max_poly),
    )
    suite.add(
        "03_boundary",
        "vertices_500_vs_498",
        format_pair(max_poly, near_max_poly),
    )

    stair = build_staircase(18)
    zig = build_zigzag(20)
    comb = build_comb(21)
    pin = build_pinwheel(4)
    chiral18 = build_chiral(18, seed=401)
    chiral21 = build_chiral(21, seed=402)
    suite.add("04_structured", "stair_rot1", format_pair(stair, rotate_points_cw(stair, 1)))
    suite.add("04_structured", "stair_rot3", format_pair(stair, rotate_points_cw(stair, 3)))
    suite.add("04_structured", "chiral18_mirror_no", format_pair(chiral18, reflect_points_x(chiral18)))
    suite.add("04_structured", "zigzag_rot2", format_pair(zig, rotate_points_cw(zig, 2)))
    suite.add("04_structured", "comb_rot1", format_pair(comb, rotate_points_cw(comb, 1)))
    suite.add("04_structured", "chiral21_mirror_no", format_pair(chiral21, reflect_points_x(chiral21)))
    suite.add("04_structured", "pinwheel_rot1", format_pair(pin, rotate_points_cw(pin, 1)))
    suite.add("04_structured", "pinwheel_rot2", format_pair(pin, rotate_points_cw(pin, 2)))
    suite.add(
        "04_structured",
        "even_vs_skewed",
        format_pair(
            stretch_coords(zig, even_spread_vals(20), even_spread_vals(20)),
            stretch_coords(rotate_points_cw(zig, 1), skewed_vals(20), skewed_vals(20)),
        ),
    )

    adv_poly = build_chiral(max_order, seed=501)
    adv_other = build_spiral_like(max_order)
    suite.add(
        "05_adversarial",
        "max_chiral_mirror",
        format_pair(
            stretch_coords(adv_poly, even_spread_vals(max_order), max_width_vals(max_order)),
            stretch_coords(reflect_points_x(adv_poly), max_width_vals(max_order), even_spread_vals(max_order)),
        ),
    )
    suite.add(
        "05_adversarial",
        "max_rot3_match",
        format_pair(
            stretch_coords(adv_poly, tight_vals(max_order), max_width_vals(max_order)),
            stretch_coords(rotate_points_cw(adv_poly, 3), skewed_vals(max_order), tight_vals(max_order)),
        ),
    )
    suite.add(
        "05_adversarial",
        "max_diff_shape_no",
        format_pair(
            stretch_coords(adv_poly, tight_vals(max_order), tight_vals(max_order)),
            stretch_coords(adv_other, tight_vals(max_order), tight_vals(max_order)),
        ),
    )
    base_40 = build_staircase(40)
    swapped_40 = build_zigzag(40)
    suite.add(
        "05_adversarial",
        "same_order_stair_vs_zig",
        format_pair(base_40, swapped_40),
    )

    suite.random_cases(make_random_pair, seeds=32, per_seed=20)

    order3_list = enumerate_permutominos_order3()
    for i, p1 in enumerate(order3_list):
        for j, p2 in enumerate(order3_list):
            suite.add("07_exhaustive", f"o3_{i}_{j}", format_pair(p1, p2))

    max_in_poly1 = stretch_coords(
        build_comb(max_order),
        max_width_vals(max_order),
        max_width_vals(max_order),
    )
    max_in_poly2 = stretch_coords(
        rotate_points_cw(build_comb(max_order), 2),
        max_width_vals(max_order),
        max_width_vals(max_order),
    )
    suite.add("08_max_input", "max_9984b_match", format_pair(max_in_poly1, max_in_poly2))

    max_out_poly1 = stretch_coords(
        build_zigzag(max_order),
        max_width_vals(max_order),
        max_width_vals(max_order),
    )
    max_out_poly2 = stretch_coords(
        rotate_points_cw(build_zigzag(max_order), 1),
        max_width_vals(max_order),
        max_width_vals(max_order),
    )
    suite.add("09_max_output", "yes_4b", format_pair(max_out_poly1, max_out_poly2))

    s1_l1, s1_l2 = SAMPLE_1.strip().splitlines()
    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        f"\n   {s1_l1.replace(' ', '  ')}   \n\n  {s1_l2.replace(' ', '   ')}  \n\n",
        raw=True,
    )
    s2_l1, s2_l2 = SAMPLE_2.strip().splitlines()
    suite.add(
        "10_format",
        "extra_blank_no",
        f"{s2_l1}\n\n\n{s2_l2}\n",
        raw=True,
    )

    p1_s1, p2_s1 = parse_polygons(SAMPLE_1)
    suite.add("11_state", "sample1_swapped", format_pair(p2_s1, p1_s1))
    p1_s2, p2_s2 = parse_polygons(SAMPLE_2)
    suite.add("11_state", "sample2_swapped", format_pair(p2_s2, p1_s2))

    suite.add(
        "12_numeric",
        "coord_zero_to_3000_extreme",
        format_pair(
            stretch_coords(build_comb(60), skewed_vals(60), max_width_vals(60)),
            stretch_coords(rotate_points_cw(build_comb(60), 3), max_width_vals(60), skewed_vals(60)),
        ),
    )
    suite.add(
        "12_numeric",
        "tiny_vs_max_gap",
        format_pair(
            stretch_coords(build_staircase(15), tight_vals(15), tight_vals(15)),
            stretch_coords(rotate_points_cw(build_staircase(15), 2), even_spread_vals(15), skewed_vals(15)),
        ),
    )

    chiral_long = build_chiral(max_order, seed=1301)
    suite.add(
        "13_long_run",
        "max_spiral_rot3_sparse",
        format_pair(
            stretch_coords(max_poly, even_spread_vals(max_order), skewed_vals(max_order)),
            stretch_coords(rotate_points_cw(max_poly, 3), skewed_vals(max_order), even_spread_vals(max_order)),
        ),
    )
    suite.add(
        "13_long_run",
        "max_chiral_mirror_sparse",
        format_pair(
            stretch_coords(chiral_long, skewed_vals(max_order), max_width_vals(max_order)),
            stretch_coords(reflect_points_x(chiral_long), max_width_vals(max_order), skewed_vals(max_order)),
        ),
    )

    extreme_poly = build_chiral(max_order, seed=1401)
    suite.add(
        "14_extreme",
        "max_n_coord_rot3_yes",
        format_pair(
            stretch_coords(extreme_poly, max_width_vals(max_order), max_width_vals(max_order)),
            stretch_coords(rotate_points_cw(extreme_poly, 3), max_width_vals(max_order), max_width_vals(max_order)),
        ),
    )

    suite.add("15_envelope", "no_trailing_newline", SAMPLE_1.rstrip("\n"), raw=True)
    suite.add(
        "15_envelope",
        "crlf_and_trailing_spaces",
        f"{s1_l1}  \r\n{s1_l2} \t \r\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_and_leading_zeros",
        "\t".join(f"00{tok}" for tok in s1_l1.split())
        + "\n   \t  \n"
        + "\t".join(f"0{tok}" for tok in s1_l2.split())
        + "\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "no_nl_no_case",
        SAMPLE_2.rstrip("\n"),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "SWERC14G takes two fixed rectilinear polygons of at most 500 vertices with no recursive tree or graph structure; compression and 4-rotation checks are flat iterative loops.",
    )

    suite.add(
        "17_memory",
        "max_500_vertices_max_grid",
        format_pair(
            stretch_coords(build_staircase(max_order), max_width_vals(max_order), max_width_vals(max_order)),
            stretch_coords(rotate_points_cw(build_staircase(max_order), 2), max_width_vals(max_order), max_width_vals(max_order)),
        ),
    )

    suite.skip(
        "18_precision",
        "SWERC14G uses only exact integer grid coordinates 0..3000, integer rank compression, and exact integer 90-degree rotations with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "SWERC14G compares compressed vertex arrays directly across at most 500 vertices and 4 rotations with no hash table, hash set, or polynomial string hashing.",
    )

    sample1_first, _ = parse_polygons(SAMPLE_1)
    chiral_trap = compress_points(sample1_first)
    assert oracle(format_pair(chiral_trap, reflect_points_x(chiral_trap))) == "no\n"
    suite.add(
        "20_heuristic_trap",
        "area_edge_hist_mirror_trap",
        format_pair(chiral_trap, reflect_points_x(chiral_trap)),
    )
    trap_big = build_chiral(25, seed=2001)
    suite.add(
        "20_heuristic_trap",
        "large_chiral_mirror_trap",
        format_pair(
            stretch_coords(trap_big, tight_vals(25), even_spread_vals(25)),
            stretch_coords(reflect_points_x(trap_big), even_spread_vals(25), tight_vals(25)),
        ),
    )

    report = suite.write()
    print(
        f"SWERC14G generated: {report['case_count']} cases, "
        f"{report['random_seed_count']} seeds, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
