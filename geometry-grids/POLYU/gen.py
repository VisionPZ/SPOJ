#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def oracle_case(tris):
    active = []
    xs_set = []
    all_edges = []
    for tri in tris:
        x0, y0, x1, y1, x2, y2 = tri
        area2 = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if abs(area2) <= 1e-12:
            continue
        pts = ((x0, y0), (x1, y1), (x2, y2))
        edges = []
        for idx in range(3):
            pt_p = pts[idx]
            pt_q = pts[(idx + 1) % 3]
            xs_set.append(pt_p[0])
            if abs(pt_p[0] - pt_q[0]) > 1e-14:
                if pt_p[0] > pt_q[0]:
                    pt_p, pt_q = pt_q, pt_p
                slope = (pt_q[1] - pt_p[1]) / (pt_q[0] - pt_p[0])
                edge = (pt_p[0], pt_p[1], pt_q[0], pt_q[1], slope)
                edges.append(edge)
                all_edges.append(edge)
        min_x = min(x0, x1, x2)
        max_x = max(x0, x1, x2)
        active.append((min_x, max_x, edges))
    if not active:
        return 0.0
    edge_cnt = len(all_edges)
    for i in range(edge_cnt):
        x1, y1, x2, y2, m1 = all_edges[i]
        b1 = y1 - m1 * x1
        for j in range(i + 1, edge_cnt):
            x3, y3, x4, y4, m2 = all_edges[j]
            if x2 <= x3 or x4 <= x1:
                continue
            dm = m1 - m2
            if abs(dm) <= 1e-13:
                continue
            ix = ((y3 - m2 * x3) - b1) / dm
            lo_x = x1 if x1 > x3 else x3
            hi_x = x2 if x2 < x4 else x4
            if lo_x < ix < hi_x:
                xs_set.append(ix)
    xs_set.sort()
    total = 0.0
    for i in range(len(xs_set) - 1):
        xl = xs_set[i]
        xr = xs_set[i + 1]
        dx = xr - xl
        if dx <= 1e-12:
            continue
        xm = 0.5 * (xl + xr)
        spans = []
        for min_x, max_x, edges in active:
            if min_x >= xm or max_x <= xm:
                continue
            ys = [y1 + slope * (xm - x1) for x1, y1, x2, y2, slope in edges if x1 <= xm <= x2]
            if len(ys) >= 2:
                lo_y = min(ys)
                hi_y = max(ys)
                if hi_y > lo_y:
                    spans.append((lo_y, hi_y))
        if not spans:
            continue
        spans.sort()
        cur_l, cur_r = spans[0]
        cov = 0.0
        for lo_y, hi_y in spans[1:]:
            if lo_y > cur_r:
                cov += cur_r - cur_l
                cur_l, cur_r = lo_y, hi_y
            elif hi_y > cur_r:
                cur_r = hi_y
        cov += cur_r - cur_l
        total += dx * cov
    return max(0.0, total)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_cnt = int(tokens[pos])
    pos += 1
    lines = []
    for idx in range(1, case_cnt + 1):
        tri_cnt = int(tokens[pos])
        pos += 1
        tris = []
        for _ in range(tri_cnt):
            vals = [float(tokens[pos + k]) for k in range(6)]
            pos += 6
            tris.append(vals)
        area = oracle_case(tris)
        lines.append(f"Case {idx}: {area:.3f}")
    return "\n".join(lines) + "\n"


def fmt_num(val):
    if val == int(val) and abs(val) < 1e9:
        return str(int(val))
    return f"{val:.3f}"


def fmt_case(tris, fmt=fmt_num):
    out_lines = [str(len(tris))]
    for tri in tris:
        out_lines.append(" ".join(fmt(v) for v in tri))
    return "\n".join(out_lines)


def fmt_suite(cases, fmt=fmt_num):
    out_lines = [str(len(cases))]
    for tris in cases:
        out_lines.append(fmt_case(tris, fmt))
    return "\n".join(out_lines) + "\n"


def expected_lines(areas):
    return "\n".join(f"Case {i + 1}: {a:.3f}" for i, a in enumerate(areas)) + "\n"


def tri_pts(x0, y0, x1, y1, x2, y2):
    return [x0, y0, x1, y1, x2, y2]


def transform_tri(tri, mode, rng):
    pts = [(tri[0], tri[1]), (tri[2], tri[3]), (tri[4], tri[5])]
    new_pts = []
    for x, y in pts:
        if mode == 1:
            new_pts.append((-y, x))
        elif mode == 2:
            new_pts.append((-x, -y))
        elif mode == 3:
            new_pts.append((y, -x))
        elif mode == 4:
            new_pts.append((-x, y))
        elif mode == 5:
            new_pts.append((x, -y))
        elif mode == 6:
            new_pts.append((y, x))
        elif mode == 7:
            new_pts.append((-y, -x))
        else:
            new_pts.append((x, y))
    rng.shuffle(new_pts)
    return [new_pts[0][0], new_pts[0][1], new_pts[1][0], new_pts[1][1], new_pts[2][0], new_pts[2][1]]


def assert_oracle():
    assert abs(oracle_case([[0, 0, 1, 0, 1, 1]]) - 0.5) < 1e-12
    assert abs(oracle_case([[0, 0, 1, 0, 1, 1], [0, 0, 0, 1, 1, 1]]) - 1.0) < 1e-12
    assert oracle_case([[0, 0, 1, 1, 2, 2], [3, 3, 3, 3, 3, 3]]) == 0.0
    assert abs(oracle_case([[0, 0, 2, 0, 0, 2], [0, 0, 2, 2, 0, 2]]) - 3.0) < 1e-12


def make_random_block(rng, per_seed):
    case_cnt = rng.randint(2, 8)
    cases = []
    for _ in range(case_cnt):
        tri_cnt = rng.randint(1, 22)
        mode = rng.randint(0, 4)
        tris = []
        if mode == 0:
            for _ in range(tri_cnt):
                tris.append([round(rng.uniform(-100, 100), 3) for _ in range(6)])
        elif mode == 1:
            for _ in range(tri_cnt):
                tris.append([rng.randint(-5, 5) for _ in range(6)])
        elif mode == 2:
            for _ in range(tri_cnt):
                tris.append([round(rng.uniform(-10000, 10000), 3) for _ in range(6)])
        elif mode == 3:
            cx = rng.uniform(-5000, 5000)
            cy = rng.uniform(-5000, 5000)
            rad = rng.uniform(0.5, 50.0)
            for _ in range(tri_cnt):
                tris.append([round(cx + rng.uniform(-rad, rad), 3) if k % 2 == 0 else round(cy + rng.uniform(-rad, rad), 3) for k in range(6)])
        else:
            for _ in range(tri_cnt):
                if rng.random() < 0.25:
                    x0 = round(rng.uniform(-20, 20), 2)
                    y0 = round(rng.uniform(-20, 20), 2)
                    tris.append([x0, y0, x0 + 1, y0 + 1, x0 + 2, y0 + 2])
                else:
                    tris.append([round(rng.uniform(-20, 20), 2) for _ in range(6)])
        cases.append(tris)
    return fmt_suite(cases)


def main():
    assert_oracle()
    suite = Suite(
        "POLYU",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=560000,
        max_output_bytes=2292,
    )

    suite.sample(
        "2\n"
        "1\n"
        "0 0 1 0 1 1\n"
        "2\n"
        "0 0 1 0 1 1\n"
        "0 0 0 1 1 1\n"
    )

    suite.add("02_tiny", "zero_tris", fmt_suite([[]]))
    suite.add("02_tiny", "single_point", fmt_suite([[[5, 5, 5, 5, 5, 5]]]))
    suite.add("02_tiny", "collinear_seg", fmt_suite([[[0, 0, 1, 1, 2, 2], [0, 0, 0, 5, 0, 10]]]))
    suite.add("02_tiny", "unit_tri", fmt_suite([[[0, 0, 1, 0, 0, 1]]]))
    suite.add("02_tiny", "vertex_touch", fmt_suite([[[0, 0, 1, 0, 0, 1], [1, 0, 2, 0, 2, 1]]]))
    suite.add("02_tiny", "tiny_valid", fmt_suite([[[0, 0, 0.1, 0, 0, 0.1], [0.05, 0, 0.15, 0, 0.1, 0.1]]]))

    full_cover = [
        [-10000, -10000, 10000, -10000, 10000, 10000],
        [-10000, -10000, 10000, 10000, -10000, 10000],
    ]
    suite.add("03_boundary", "full_square", fmt_suite([full_cover]), expected=expected_lines([400000000.0]))
    suite.add("03_boundary", "half_square", fmt_suite([[[ -10000, -10000, 10000, -10000, 10000, 10000 ]]]))
    suite.add("03_boundary", "hundred_identical", fmt_suite([[[0, 0, 10, 0, 0, 10]] * 100]))
    suite.add("03_boundary", "hundred_degen", fmt_suite([[[i, i, i + 1, i + 1, i + 2, i + 2] for i in range(100)]]))
    suite.add("03_boundary", "hundred_disjoint", fmt_suite([[[i * 10, 0, i * 10 + 1, 0, i * 10, 1] for i in range(100)]]))

    perms_6 = [
        [0, 0, 10, 0, 0, 10],
        [10, 0, 0, 10, 0, 0],
        [0, 10, 0, 0, 10, 0],
        [0, 0, 0, 10, 10, 0],
        [0, 10, 10, 0, 0, 0],
        [10, 0, 0, 0, 0, 10],
    ]
    grid_tris = []
    for row in range(5):
        for col in range(5):
            grid_tris.append([col, row, col + 1, row, col + 1, row + 1])
            grid_tris.append([col, row, col, row + 1, col + 1, row + 1])
    nested = [[0, 0, k, 0, 0, k] for k in range(1, 21)]
    collinear_mix = [
        [0, 0, 10, 0, 5, 5],
        [2, 0, 8, 0, 5, 3],
        [1, 0, 9, 0, 4, 4],
        [3, 0, 7, 0, 5, -4],
        [0, 0, 4, 0, 2, -2],
        [6, 0, 10, 0, 8, 2],
    ]
    vert_horiz = [
        [5, 0, 5, 10, 0, 5],
        [5, 0, 5, 10, 10, 5],
        [5, 2, 5, 8, 2, 5],
        [5, 2, 5, 8, 8, 5],
        [0, 5, 10, 5, 5, 10],
        [0, 5, 10, 5, 5, 0],
    ]
    suite.add("04_structured", "vertex_perms", fmt_suite([perms_6]))
    suite.add("04_structured", "grid_tiling", fmt_suite([grid_tris]))
    suite.add("04_structured", "nested_shared", fmt_suite([nested]))
    suite.add("04_structured", "collinear_mix", fmt_suite([collinear_mix]))
    suite.add("04_structured", "vert_horiz", fmt_suite([vert_horiz]))

    rng_adv = random.Random(20261222)
    adv_dense = [[round(rng_adv.uniform(-10000, 10000), 3) for _ in range(6)] for _ in range(100)]
    adv_rot = []
    for i in range(100):
        ang = i * (2.0 * math.pi / 100.0)
        adv_rot.append([
            round(9000.0 * math.cos(ang), 3),
            round(9000.0 * math.sin(ang), 3),
            round(9000.0 * math.cos(ang + 2.1), 3),
            round(9000.0 * math.sin(ang + 2.1), 3),
            round(9000.0 * math.cos(ang + 4.2), 3),
            round(9000.0 * math.sin(ang + 4.2), 3),
        ])
    adv_star = [
        [
            0.0, 0.0,
            round(10000.0 * math.cos(i * 0.06), 3),
            round(10000.0 * math.sin(i * 0.06), 3),
            round(10000.0 * math.cos(i * 0.06 + 0.35), 3),
            round(10000.0 * math.sin(i * 0.06 + 0.35), 3),
        ]
        for i in range(100)
    ]
    adv_lattice = [[rng_adv.randint(0, 4) for _ in range(6)] for _ in range(100)]
    suite.add("05_adversarial", "dense_100", fmt_suite([adv_dense]))
    suite.add("05_adversarial", "rotated_100", fmt_suite([adv_rot]))
    suite.add("05_adversarial", "star_100", fmt_suite([adv_star]))
    suite.add("05_adversarial", "lattice_100", fmt_suite([adv_lattice]))

    suite.random_cases(make_random_block, seeds=36, per_seed=50)

    def exhaustive_2x2():
        verts = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1)]
        tris = []
        for i in range(len(verts)):
            for j in range(i + 1, len(verts)):
                for k in range(j + 1, len(verts)):
                    p0, p1, p2 = verts[i], verts[j], verts[k]
                    if (p1[0] - p0[0]) * (p2[1] - p0[1]) != (p1[1] - p0[1]) * (p2[0] - p0[0]):
                        tris.append([p0[0], p0[1], p1[0], p1[1], p2[0], p2[1]])
        return [("pairs_0", fmt_suite([[tris[a], tris[b]] for a in range(len(tris)) for b in range(a, len(tris))][:60]))]

    suite.exhaustive_cases(exhaustive_2x2)
    suite.add("07_exhaustive", "two_by_two_all", fmt_suite([
        [[0, 0, 1, 0, 0, 1], [1, 0, 1, 1, 0, 1]],
        [[0, 0, 1, 0, 1, 1], [0, 0, 1, 1, 0, 1]],
        [[0, 0, 2, 0, 0, 2], [1, 0, 2, 1, 0, 1]],
        [[0, 0, 2, 0, 1, 1], [0, 1, 2, 1, 1, 0]],
        [[0, 0, 2, 0, 2, 2], [0, 0, 0, 2, 2, 2]],
    ]))

    rng_max = random.Random(20260808)
    max_in_cases = []
    for _ in range(100):
        tris = [
            [-10000.0, -10000.0, 10000.0, -10000.0, 10000.0, 10000.0],
            [-10000.0, -10000.0, 10000.0, 10000.0, -10000.0, 10000.0],
        ]
        for _ in range(98):
            tris.append([round(rng_max.uniform(-9999.999, 9999.999), 3) for _ in range(6)])
        max_in_cases.append(tris)
    suite.add(
        "08_max_input",
        "full_t100_n100",
        fmt_suite(max_in_cases, fmt=lambda v: f"{v:.3f}"),
        expected=expected_lines([400000000.0] * 100),
    )

    max_out_cases = [full_cover for _ in range(100)]
    suite.add(
        "09_max_output",
        "full_100_areas",
        fmt_suite(max_out_cases),
        expected=expected_lines([400000000.0] * 100),
    )

    fmt_text = (
        "\n  3  \n\n"
        "  2\n"
        "  +0   0   1.   0.0   .5   1.0  \n"
        "  0  0   0  1   1   1\n\n"
        "1\n"
        "1e-3  -2e-3   1.5e2  0.0   2.5E+1  3.0E+1\n"
        "0\n"
    )
    suite.add("10_format", "ws_plus_sci", fmt_text)

    state_cases = [
        [],
        [[0, 0, 100, 0, 0, 100]],
        [[i, 0, i + 1, 0, i, 1] for i in range(100)],
        [],
        [[0, 0, 1, 0, 1, 1], [0, 0, 0, 1, 1, 1]],
        [[0, 0, 10000, 0, 0, 10000]] * 50,
        [],
    ]
    suite.add("11_state", "alternating", fmt_suite(state_cases))

    suite.add("12_numeric", "corners_and_scales", fmt_suite([
        [[9999.1, 9999.1, 10000.0, 9999.1, 10000.0, 10000.0]],
        [[-10000.0, -10000.0, -9999.1, -10000.0, -10000.0, -9999.1]],
        [[-10000.0, 10000.0, 10000.0, -10000.0, 10000.0, 10000.0]],
        [[0, 0, 0.001, 0, 0, 0.001], [0, 0, 10000, 0, 0, 10000]],
        [[0, 0, 1, 0, 0, 0.001], [10, 0, 11, 0, 10, 0.003], [20, 0, 21, 0, 20, 0.005]],
    ]))

    rng_lr = random.Random(20261313)
    base_configs = []
    base_areas = []
    for _ in range(10):
        cfg = [[round(rng_lr.uniform(-10000, 10000), 3) for _ in range(6)] for _ in range(100)]
        base_configs.append(cfg)
        base_areas.append(oracle_case(cfg))
    lr_cases = []
    lr_areas = []
    for idx in range(100):
        src = base_configs[idx % 10]
        mode = idx % 8
        cur = [transform_tri(tri, mode, rng_lr) for tri in src]
        rng_lr.shuffle(cur)
        lr_cases.append(cur)
        lr_areas.append(base_areas[idx % 10])
    suite.add(
        "13_long_run",
        "t100_n100_overlap",
        fmt_suite(lr_cases, fmt=lambda v: f"{v:.3f}"),
        expected=expected_lines(lr_areas),
    )

    rng_ext = random.Random(20261414)
    ext_cases = []
    for idx in range(100):
        tris = [
            [-10000.0, -10000.0, 10000.0, -10000.0, 10000.0, 10000.0],
            [-10000.0, -10000.0, 10000.0, 10000.0, -10000.0, 10000.0],
        ]
        for k in range(98):
            if k % 10 == 0:
                tris.append([
                    -10000.0 + k * 5.0, -10000.0,
                    10000.0, -10000.0 + k * 5.0,
                    -10000.0, 10000.0,
                ])
            else:
                tris.append([round(rng_ext.uniform(-10000, 10000), 3) for _ in range(6)])
        rng_ext.shuffle(tris)
        ext_cases.append(tris)
    suite.add(
        "14_extreme",
        "combined_maxima",
        fmt_suite(ext_cases, fmt=lambda v: f"{v:.3f}"),
        expected=expected_lines([400000000.0] * 100),
    )

    env_text = (
        "0002\r\n"
        "0001\t  \r\n"
        "00.0\t00.0   0010.0  0  0010.0\t0010.0  \r\n"
        "0002\r\n"
        "-001.5\t0\t+001.5\t0\t0\t002.0\r\n"
        "0\t0\t002.0\t0\t0\t002.0"
    )
    suite.add("15_envelope", "crlf_tabs_no_eof_nl", env_text, raw=True)

    suite.skip(
        "16_recursion",
        "triangle union uses iterative edge clipping and interval merging with no recursion or graph traversal",
    )
    suite.skip(
        "17_memory",
        "constraints cap T<=100 and N<=100, keeping total triangle storage below a few kilobytes",
    )

    suite.add("18_precision", "thin_and_nearly_collinear", fmt_suite([
        [[0, 0, 10000, 0, 10000, 1e-5], [0, 0, 10000, 1e-5, 0, 2e-5], [0, 0, 10000, 0, 5000, 1e-5]],
        [
            [0, 0, 10000, 0, 5000, 100],
            [0, 1e-9, 10000, 1e-9, 5000, 100],
            [0, 1e-8, 10000, 1e-8, 5000, -100],
            [0, 1e-6, 10000, 1e-6, 5000, 50],
            [0, 1e-4, 10000, 1e-4, 5000, -50],
        ],
        [[0, 0, 1, 0, 0, 0.001], [2, 0, 3, 0, 2, 0.003], [4, 0, 5, 0, 4, 0.005], [6, 0, 7, 0, 6, 0.007]],
        [[9990, 9990, 10000, 9990, 9995, 9990.001], [9990, 9990, 10000, 9990, 9995, 9990.002]],
    ], fmt=repr))

    suite.skip(
        "19_collision",
        "the algorithm uses geometry and interval sorting with no hash tables or keyed buckets",
    )

    star_of_david = [
        [0, 2, -2, -1, 2, -1],
        [0, -2, -2, 1, 2, 1],
    ]
    three_way = [
        [0, 0, 4, 0, 2, 4],
        [1, 0, 5, 0, 3, 4],
        [0.5, 1, 4.5, 1, 2.5, 5],
    ]
    frac_trap = [
        [0.1, 0.1, 0.9, 0.1, 0.9, 0.9],
        [0.1, 0.1, 0.1, 0.9, 0.9, 0.9],
    ]
    suite.add("20_heuristic_trap", "star_and_three_way", fmt_suite([
        star_of_david,
        three_way,
        frac_trap,
        [[0, 0, 0, 4, 4, 0], [0, 0, 4, 0, 0, 4], [0, 0, 4, 4, 4, 0]],
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
