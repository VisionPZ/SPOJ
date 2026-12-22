#!/usr/bin/env python3
from fractions import Fraction
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_TEXT = """1
5 72 66
92 23 68
60 60 49
74 78 33
67 76 27
"""

MAX_INPUT_BYTES = 4 + 999 * 45
MAX_OUTPUT_BYTES = 999 * 2


def cross_product(first, second):
    return (
        first[1] * second[2] - first[2] * second[1],
        first[2] * second[0] - first[0] * second[2],
        first[0] * second[1] - first[1] * second[0],
    )


def dot_product(first, second):
    return first[0] * second[0] + first[1] * second[1] + first[2] * second[2]


def vec_sub(first, second):
    return (first[0] - second[0], first[1] - second[1], first[2] - second[2])


def solve_barycentric_fraction(vertices, query):
    matrix = [
        [Fraction(vertices[col][0]) for col in range(4)] + [Fraction(query[0])],
        [Fraction(vertices[col][1]) for col in range(4)] + [Fraction(query[1])],
        [Fraction(vertices[col][2]) for col in range(4)] + [Fraction(query[2])],
        [Fraction(1) for _ in range(4)] + [Fraction(1)],
    ]
    for col in range(4):
        pivot = None
        for row in range(col, 4):
            if matrix[row][col] != 0:
                pivot = row
                break
        if pivot is None:
            return None
        if pivot != col:
            matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        lead = matrix[col][col]
        for entry in range(col, 5):
            matrix[col][entry] /= lead
        for row in range(4):
            if row != col and matrix[row][col] != 0:
                factor = matrix[row][col]
                for entry in range(col, 5):
                    matrix[row][entry] -= factor * matrix[col][entry]
    weights = [matrix[row][4] for row in range(4)]
    if sum(weights) != 1:
        return None
    for axis in range(3):
        if sum(weights[idx] * vertices[idx][axis] for idx in range(4)) != query[axis]:
            return None
    return weights


def point_in_tetra_halfspaces(vertices, query):
    faces = ((0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 3, 1), (1, 2, 3, 0))
    for i0, i1, i2, opp in faces:
        normal = cross_product(vec_sub(vertices[i1], vertices[i0]), vec_sub(vertices[i2], vertices[i0]))
        opp_side = dot_product(normal, vec_sub(vertices[opp], vertices[i0]))
        if opp_side == 0:
            return False
        query_side = dot_product(normal, vec_sub(query, vertices[i0]))
        if opp_side > 0 and query_side < 0:
            return False
        if opp_side < 0 and query_side > 0:
            return False
    return True


def oracle_case_fraction(points):
    matches = []
    for candidate in range(5):
        others = [points[idx] for idx in range(5) if idx != candidate]
        weights = solve_barycentric_fraction(others, points[candidate])
        if weights is not None and all(weight >= 0 for weight in weights):
            matches.append(candidate + 1)
    assert len(matches) == 1, f"expected unique interior point, got {matches} for {points}"
    return matches[0]


def oracle_case_halfspaces(points):
    matches = []
    for candidate in range(5):
        others = [points[idx] for idx in range(5) if idx != candidate]
        if point_in_tetra_halfspaces(others, points[candidate]):
            matches.append(candidate + 1)
    assert len(matches) == 1, f"expected unique interior point, got {matches} for {points}"
    return matches[0]


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    pos = 1
    lines = []
    for _ in range(case_count):
        points = []
        for _ in range(5):
            points.append((int(tokens[pos]), int(tokens[pos + 1]), int(tokens[pos + 2])))
            pos += 3
        lines.append(str(oracle_case_halfspaces(points)))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_cases(cases, sep="\n", line_end="\n", lead="", trail="", coord_sep=" "):
    parts = [f"{lead}{len(cases)}{trail}{line_end}"]
    for idx, points in enumerate(cases):
        if idx > 0 and sep != "\n":
            parts.append(sep)
        for pt in points:
            parts.append(f"{lead}{pt[0]}{coord_sep}{pt[1]}{coord_sep}{pt[2]}{trail}{line_end}")
    return "".join(parts)


def tetra_volume_six(a, b, c, d):
    return dot_product(vec_sub(b, a), cross_product(vec_sub(c, a), vec_sub(d, a)))


def is_strict_inside(vertices, pt):
    weights = solve_barycentric_fraction(vertices, pt)
    return weights is not None and all(w > 0 for w in weights)


def random_strict_case(rng, low=0, high=99, allow_boundary=False):
    while True:
        vertices = [
            (rng.randint(low, high), rng.randint(low, high), rng.randint(low, high))
            for _ in range(4)
        ]
        if tetra_volume_six(*vertices) == 0:
            continue
        if allow_boundary and rng.random() < 0.12:
            mode = rng.choice(("face", "edge"))
            if mode == "face":
                u = rng.randint(1, 3)
                v = rng.randint(1, 3)
                w = rng.randint(1, 3)
                total = u + v + w
                xs = u * vertices[0][0] + v * vertices[1][0] + w * vertices[2][0]
                ys = u * vertices[0][1] + v * vertices[1][1] + w * vertices[2][1]
                zs = u * vertices[0][2] + v * vertices[1][2] + w * vertices[2][2]
                if xs % total == 0 and ys % total == 0 and zs % total == 0:
                    pt = (xs // total, ys // total, zs // total)
                    if pt not in vertices:
                        pts = vertices + [pt]
                        rng.shuffle(pts)
                        return pts
            else:
                xs = vertices[0][0] + vertices[1][0]
                ys = vertices[0][1] + vertices[1][1]
                zs = vertices[0][2] + vertices[1][2]
                if xs % 2 == 0 and ys % 2 == 0 and zs % 2 == 0:
                    pt = (xs // 2, ys // 2, zs // 2)
                    if pt not in vertices:
                        pts = vertices + [pt]
                        rng.shuffle(pts)
                        return pts
        cx = sum(v[0] for v in vertices) / 4.0
        cy = sum(v[1] for v in vertices) / 4.0
        cz = sum(v[2] for v in vertices) / 4.0
        bx = int(round(cx))
        by = int(round(cy))
        bz = int(round(cz))
        candidate = (bx, by, bz)
        if candidate not in vertices and low <= bx <= high and low <= by <= high and low <= bz <= high:
            if point_in_tetra_halfspaces(vertices, candidate):
                pts = vertices + [candidate]
                rng.shuffle(pts)
                return pts
        for _ in range(12):
            t1 = rng.uniform(0.1, 0.7)
            t2 = rng.uniform(0.1, 0.9 - t1)
            t3 = rng.uniform(0.1, 0.95 - t1 - t2)
            t0 = 1.0 - t1 - t2 - t3
            if t0 <= 0.05:
                continue
            px = int(round(t0 * vertices[0][0] + t1 * vertices[1][0] + t2 * vertices[2][0] + t3 * vertices[3][0]))
            py = int(round(t0 * vertices[0][1] + t1 * vertices[1][1] + t2 * vertices[2][1] + t3 * vertices[3][1]))
            pz = int(round(t0 * vertices[0][2] + t1 * vertices[1][2] + t2 * vertices[2][2] + t3 * vertices[3][2]))
            pt = (px, py, pz)
            if pt not in vertices and low <= px <= high and low <= py <= high and low <= pz <= high:
                if point_in_tetra_halfspaces(vertices, pt):
                    pts = vertices + [pt]
                    rng.shuffle(pts)
                    return pts


def permute_case(base_pts, target_pos):
    inner = base_pts[0]
    verts = list(base_pts[1:])
    result = verts[:target_pos] + [inner] + verts[target_pos:]
    return result


def make_thin_case(shift_x=0, shift_y=0, shift_z=0, target_pos=0):
    a = (0 + shift_x, 0 + shift_y, 0 + shift_z)
    b = (90 + shift_x, 1 + shift_y, 0 + shift_z)
    c = (1 + shift_x, 90 + shift_y, 0 + shift_z)
    d = (45 + shift_x, 45 + shift_y, 1 + shift_z)
    base = [(30 + shift_x, 30 + shift_y, 0 + shift_z), a, b, c, d]
    return permute_case(base, target_pos)


def make_small_volume_strict_case(target_pos=0):
    verts = [(0, 0, 0), (50, 1, 0), (1, 50, 0), (17, 17, 2)]
    inner = (17, 17, 1)
    assert is_strict_inside(verts, inner)
    return permute_case([inner] + verts, target_pos)


def make_max_volume_case(target_pos=0, inner=(49, 49, 49)):
    verts = [(0, 0, 0), (99, 99, 0), (99, 0, 99), (0, 99, 99)]
    assert is_strict_inside(verts, inner)
    return permute_case([inner] + verts, target_pos)


def make_two_digit_case(rng):
    return random_strict_case(rng, low=10, high=99, allow_boundary=False)


def verify_oracle_constants():
    sample_pts = [(5, 72, 66), (92, 23, 68), (60, 60, 49), (74, 78, 33), (67, 76, 27)]
    assert oracle_case_fraction(sample_pts) == 3
    assert oracle_case_halfspaces(sample_pts) == 3

    simple_verts = [(0, 0, 0), (4, 0, 0), (0, 4, 0), (0, 0, 4)]
    simple_inner = (1, 1, 1)
    for pos in range(5):
        pts = permute_case([simple_inner] + simple_verts, pos)
        assert oracle_case_fraction(pts) == pos + 1
        assert oracle_case_halfspaces(pts) == pos + 1

    face_pts = [(1, 1, 0), (0, 0, 0), (4, 0, 0), (0, 4, 0), (0, 0, 4)]
    assert oracle_case_fraction(face_pts) == 1
    assert oracle_case_halfspaces(face_pts) == 1

    edge_pts = [(0, 0, 0), (4, 0, 0), (2, 0, 0), (0, 4, 0), (0, 0, 4)]
    assert oracle_case_fraction(edge_pts) == 3
    assert oracle_case_halfspaces(edge_pts) == 3

    max_pts = make_max_volume_case(4, (50, 50, 50))
    assert oracle_case_fraction(max_pts) == 5
    assert oracle_case_halfspaces(max_pts) == 5


def main():
    verify_oracle_constants()
    suite = Suite(
        "TETRAHED",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_TEXT)

    base_small = [(1, 1, 1), (0, 0, 0), (4, 0, 0), (0, 4, 0), (0, 0, 4)]
    suite.add("02_tiny", "zero_cases", "0\n")
    for pos in range(5):
        suite.add("02_tiny", f"minimal_pos_{pos + 1}", format_cases([permute_case(base_small, pos)]))
    suite.add("02_tiny", "face_interior", format_cases([[(1, 1, 0), (0, 0, 0), (4, 0, 0), (0, 4, 0), (0, 0, 4)]]))
    suite.add("02_tiny", "edge_interior", format_cases([[(2, 0, 0), (0, 0, 0), (4, 0, 0), (0, 4, 0), (0, 0, 4)]]))

    corner_cases = []
    for sx in (0, 95):
        for sy in (0, 95):
            for sz in (0, 95):
                corner_cases.append(
                    [(sx + 1, sy + 1, sz + 1), (sx, sy, sz), (sx + 4, sy, sz), (sx, sy + 4, sz), (sx, sy, sz + 4)]
                )
    suite.add("03_boundary", "all_eight_corners", format_cases(corner_cases))
    suite.add(
        "03_boundary",
        "max_cube_inscribed",
        format_cases([make_max_volume_case(pos, (49 + pos, 49, 50)) for pos in range(5)]),
    )
    suite.add(
        "03_boundary",
        "near_coord_limits",
        format_cases([
            [(1, 1, 1), (0, 0, 0), (99, 0, 0), (0, 99, 0), (0, 0, 99)],
            [(98, 98, 98), (99, 99, 99), (0, 99, 99), (99, 0, 99), (99, 99, 0)],
            [(1, 2, 1), (0, 0, 0), (99, 1, 0), (1, 99, 0), (0, 0, 99)],
        ]),
    )
    suite.add(
        "03_boundary",
        "face_on_coord_planes",
        format_cases([
            [(20, 20, 0), (0, 0, 0), (99, 0, 0), (0, 99, 0), (10, 10, 99)],
            [(0, 20, 20), (0, 0, 0), (0, 99, 0), (0, 0, 99), (99, 10, 10)],
            [(20, 0, 20), (0, 0, 0), (99, 0, 0), (0, 0, 99), (10, 99, 10)],
            [(99, 30, 30), (99, 0, 0), (99, 99, 0), (99, 0, 99), (0, 30, 30)],
        ]),
    )

    suite.add(
        "04_structured",
        "sorted_and_reversed_coords",
        format_cases([
            [(10, 20, 30), (0, 0, 0), (90, 0, 0), (0, 90, 0), (0, 0, 90)],
            [(80, 70, 60), (99, 99, 99), (9, 99, 99), (99, 9, 99), (99, 99, 9)],
        ]),
    )
    suite.add(
        "04_structured",
        "flat_slab_height_two",
        format_cases([
            [(30, 30, 1), (0, 0, 0), (99, 0, 0), (0, 99, 0), (30, 30, 2)],
            [(1, 30, 30), (0, 0, 0), (0, 99, 0), (0, 0, 99), (2, 30, 30)],
            [(30, 1, 30), (0, 0, 0), (99, 0, 0), (0, 0, 99), (30, 2, 30)],
        ]),
    )
    suite.add(
        "04_structured",
        "axis_permutations",
        format_cases([
            [(25, 25, 25), (0, 0, 0), (99, 0, 0), (0, 99, 0), (0, 0, 99)],
            [(0, 0, 0), (25, 25, 25), (99, 0, 0), (0, 99, 0), (0, 0, 99)],
            [(99, 0, 0), (0, 99, 0), (25, 25, 25), (0, 0, 0), (0, 0, 99)],
            [(0, 0, 99), (0, 99, 0), (99, 0, 0), (25, 25, 25), (0, 0, 0)],
            [(0, 0, 0), (99, 0, 0), (0, 99, 0), (0, 0, 99), (25, 25, 25)],
        ]),
    )
    suite.add(
        "04_structured",
        "equal_diagonal_shifts",
        format_cases([
            [(k + 1, k + 1, k + 1), (k, k, k), (k + 4, k, k), (k, k + 4, k), (k, k, k + 4)]
            for k in range(0, 95, 5)
        ]),
    )

    suite.add(
        "05_adversarial",
        "thin_face_interior",
        format_cases([make_thin_case(shift_x=s, shift_y=s, shift_z=s, target_pos=s % 5) for s in range(9)]),
    )
    suite.add(
        "05_adversarial",
        "thin_strict_height_two",
        format_cases([make_small_volume_strict_case(pos) for pos in range(5)]),
    )
    suite.add(
        "05_adversarial",
        "skewed_needle_edges",
        format_cases([
            [(1, 1, 1), (0, 0, 0), (99, 2, 1), (2, 99, 1), (1, 1, 4)],
            [(49, 49, 1), (0, 0, 0), (99, 98, 0), (98, 99, 0), (49, 49, 2)],
            [(50, 50, 50), (0, 0, 0), (99, 99, 98), (99, 98, 99), (98, 99, 99)],
        ]),
    )
    edge_mid_cases = [
        [(49, 49, 0), (0, 0, 0), (98, 98, 0), (0, 99, 0), (0, 0, 99)],
        [(0, 49, 49), (0, 0, 0), (0, 98, 98), (99, 0, 0), (0, 99, 0)],
        [(49, 0, 49), (0, 0, 0), (98, 0, 98), (0, 99, 0), (99, 0, 0)],
        [(49, 49, 49), (0, 0, 0), (98, 98, 98), (99, 0, 0), (0, 99, 0)],
    ]
    suite.add("05_adversarial", "strict_edge_midpoints", format_cases(edge_mid_cases))

    def make_random_block(rng, count):
        cases = [random_strict_case(rng, low=0, high=99, allow_boundary=True) for _ in range(count)]
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    sample_pts = [(5, 72, 66), (92, 23, 68), (60, 60, 49), (74, 78, 33), (67, 76, 27)]
    sample_perms = [list(perm) for perm in itertools.permutations(sample_pts)]
    suite.add("07_exhaustive", "sample_all_120_perms", format_cases(sample_perms))

    small_verts = [(0, 0, 0), (4, 0, 0), (0, 4, 0), (0, 0, 4)]
    lattice_cases = []
    for x in range(5):
        for y in range(5):
            for z in range(5):
                pt = (x, y, z)
                if pt in small_verts:
                    continue
                if point_in_tetra_halfspaces(small_verts, pt):
                    lattice_cases.append([pt] + small_verts)
    suite.add("07_exhaustive", "small_tetra_all_lattice", format_cases(lattice_cases))

    max_in_rng = random.Random(20260808)
    max_in_cases = [make_two_digit_case(max_in_rng) for _ in range(999)]
    max_in_text = format_cases(max_in_cases)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_BYTES
    suite.add("08_max_input", "t999_two_digit", max_in_text)

    max_out_rng = random.Random(20260909)
    max_out_cases = [random_strict_case(max_out_rng, low=0, high=99, allow_boundary=True) for _ in range(999)]
    suite.add("09_max_output", "t999_mixed", format_cases(max_out_cases))

    fmt_cases = [sample_pts, permute_case(base_small, 2), make_max_volume_case(4, (50, 50, 50))]
    suite.add("10_format", "blank_lines_between_cases", format_cases(fmt_cases, sep="\n\n"))
    suite.add("10_format", "leading_trailing_spaces", format_cases(fmt_cases, lead="  ", trail="   ", coord_sep="   "))
    suite.add("10_format", "crlf_lines", format_cases(fmt_cases, line_end="\r\n"), raw=True, expected=oracle(format_cases(fmt_cases)))

    suite.add("11_state", "repeated_identical", format_cases([sample_pts] * 50))
    suite.add("11_state", "alternating_positions", format_cases([permute_case(base_small, idx % 5) for idx in range(50)]))

    numeric_cases = []
    for inner in ((1, 1, 1), (49, 49, 49), (50, 50, 50), (33, 33, 33), (20, 40, 59)):
        numeric_cases.append(make_max_volume_case(inner[0] % 5, inner))
    numeric_cases.append(make_small_volume_strict_case(0))
    numeric_cases.append(make_small_volume_strict_case(1))
    numeric_cases.append(make_small_volume_strict_case(2))
    numeric_cases.append(make_small_volume_strict_case(3))
    numeric_cases.append(make_small_volume_strict_case(4))
    suite.add("12_numeric", "volume_extremes", format_cases(numeric_cases))
    suite.add(
        "12_numeric",
        "cofactor_parity_sweep",
        format_cases([permute_case([(50, 50, 50), (0, 0, 0), (99, 99, 0), (99, 0, 99), (0, 99, 99)], p) for p in range(5)]),
    )

    long_rng = random.Random(20261313)
    long_cases = []
    for idx in range(999):
        if idx % 3 == 0:
            long_cases.append(make_thin_case(idx % 9, (idx * 2) % 9, idx % 10, idx % 5))
        elif idx % 3 == 1:
            long_cases.append(make_max_volume_case(idx % 5, (40 + (idx % 20), 40 + ((idx * 3) % 20), 40 + ((idx * 7) % 20))))
        else:
            long_cases.append(random_strict_case(long_rng, low=10, high=99, allow_boundary=True))
    suite.add("13_long_run", "t999_adversarial_mix", format_cases(long_cases))

    extreme_rng = random.Random(20261414)
    extreme_fixed = []
    for idx in range(999):
        if idx % 4 == 0:
            s = idx % 8
            extreme_fixed.append(make_thin_case(s, s, s, idx % 5))
        elif idx % 4 == 1:
            base = [(10, 10, 10), (99, 11, 10), (11, 99, 10), (27, 27, 12)]
            inner = (27, 27, 11)
            extreme_fixed.append(permute_case([inner] + base, idx % 5))
        elif idx % 4 == 2:
            base = [(10, 10, 10), (99, 99, 10), (99, 10, 99), (10, 99, 99)]
            inner = (50, 50, 50)
            extreme_fixed.append(permute_case([inner] + base, idx % 5))
        else:
            extreme_fixed.append(make_two_digit_case(extreme_rng))
    suite.add("14_extreme", "t999_combined_extremes", format_cases(extreme_fixed))

    env_cases = [sample_pts, make_small_volume_strict_case(3)]
    no_nl = format_cases(env_cases).rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", no_nl, raw=True, expected=oracle(no_nl))
    leading_zero = (
        "0002\n"
        "05 072 066\n"
        "092 023 068\n"
        "060 060 049\n"
        "074 078 033\n"
        "067 076 027\n"
        "00 00 00\n"
        "04 00 00\n"
        "00 04 00\n"
        "00 00 04\n"
        "01 01 01\n"
    )
    suite.add("15_envelope", "leading_zeros", leading_zero)
    tabs_text = format_cases(env_cases, coord_sep="\t", trail="\t ")
    suite.add("15_envelope", "tabs_and_trailing_space", tabs_text)
    blank_sep = format_cases(env_cases, sep="\n   \n\t\n", line_end="\r\n")
    suite.add("15_envelope", "blank_only_separators_crlf", blank_sep, raw=True, expected=oracle(blank_sep))

    suite.skip("16_recursion", "TETRAHED processes each 5-point test case iteratively with fixed-size arrays and zero recursion.")
    suite.skip("17_memory", "TETRAHED has T < 1000 and 5 points per case (45 KB max input), so it uses only constant working memory.")

    prec_near_plane = []
    v0, v1, v2, v3 = (0, 0, 0), (99, 98, 0), (98, 0, 99), (0, 99, 98)
    for px in range(1, 5):
        for py in range(1, 5):
            for pz in range(1, 5):
                pt = (px, py, pz)
                if is_strict_inside([v0, v1, v2, v3], pt):
                    prec_near_plane.append(permute_case([pt, v0, v1, v2, v3], len(prec_near_plane) % 5))
    suite.add("18_precision", "near_plane_strict_ratio", format_cases(prec_near_plane))
    suite.add(
        "18_precision",
        "exact_face_and_shifted",
        format_cases([
            [(2, 2, 0), (0, 0, 0), (99, 0, 0), (0, 99, 0), (99, 99, 1)],
            [(2, 2, 0), (0, 0, 0), (99, 0, 0), (0, 99, 0), (1, 1, 1)],
            [(49, 49, 1), (0, 0, 0), (99, 97, 0), (97, 99, 0), (49, 49, 2)],
        ]),
    )
    min_pos_cases = []
    for offset in range(1, 8):
        verts = [(0, 0, 0), (99, 0, 0), (0, 99, 0), (1, 1, 2)]
        inner = (offset, offset, 1)
        if point_in_tetra_halfspaces(verts, inner):
            min_pos_cases.append(permute_case([inner] + verts, offset % 5))
    suite.add("18_precision", "unit_height_razor", format_cases(min_pos_cases))

    suite.skip("19_collision", "TETRAHED operates on 5 fixed 3D integer points per test case and uses no hash table or key container.")

    trap_bbox_verts = [(0, 0, 0), (90, 0, 0), (0, 90, 0), (0, 0, 90)]
    trap_bbox_inner = (1, 1, 1)
    suite.add(
        "20_heuristic_trap",
        "centroid_and_bbox_trap",
        format_cases([
            permute_case([trap_bbox_inner] + trap_bbox_verts, pos) for pos in range(5)
        ]),
    )
    trap_corner_verts = [(0, 0, 0), (99, 0, 0), (0, 99, 0), (0, 0, 99)]
    trap_corner_inner = (1, 1, 96)
    assert is_strict_inside(trap_corner_verts, trap_corner_inner)
    suite.add(
        "20_heuristic_trap",
        "closest_to_vertex_trap",
        format_cases([
            permute_case([trap_corner_inner] + trap_corner_verts, pos) for pos in range(5)
        ]),
    )
    trap_centroid_verts = [(0, 0, 0), (99, 99, 0), (99, 0, 99), (0, 99, 99)]
    trap_centroid_inner = (1, 2, 2)
    assert is_strict_inside(trap_centroid_verts, trap_centroid_inner)
    suite.add(
        "20_heuristic_trap",
        "far_from_centroid_trap",
        format_cases([
            permute_case([trap_centroid_inner] + trap_centroid_verts, pos) for pos in range(5)
        ]),
    )

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"{report['random_seed_count']} seeds, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
