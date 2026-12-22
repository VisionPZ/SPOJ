#!/usr/bin/env python3
from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_input(text: str) -> list[tuple[int, int, int, int]]:
    tokens = text.split()
    assert tokens, "empty input"
    count = int(tokens[0])
    assert count >= 1, f"invalid N={count}"
    assert len(tokens) == 1 + 4 * count, f"expected {1 + 4 * count} tokens, got {len(tokens)}"
    segments = []
    pos = 1
    for _ in range(count):
        x1 = int(tokens[pos])
        y1 = int(tokens[pos + 1])
        x2 = int(tokens[pos + 2])
        y2 = int(tokens[pos + 3])
        pos += 4
        assert 0 <= x1 <= 1000 and 0 <= y1 <= 1000
        assert 0 <= x2 <= 1000 and 0 <= y2 <= 1000
        segments.append((x1, y1, x2, y2))
    return segments


def oracle(text: str) -> str:
    raw = parse_input(text)
    segs = [s for s in raw if not (s[0] == s[2] and s[1] == s[3])]
    if len(segs) < 3:
        return "0\n"

    def line_key(seg: tuple[int, int, int, int]) -> tuple[int, int, int]:
        x1, y1, x2, y2 = seg
        dx = x2 - x1
        dy = y2 - y1
        g = math.gcd(dx, dy)
        dx //= g
        dy //= g
        if dx < 0 or (dx == 0 and dy < 0):
            dx = -dx
            dy = -dy
        a = -dy
        b = dx
        c = a * x1 + b * y1
        return (a, b, c)

    def intersect_lines(
        l1: tuple[int, int, int], l2: tuple[int, int, int]
    ) -> tuple[Fraction, Fraction] | None:
        a1, b1, c1 = l1
        a2, b2, c2 = l2
        det = a1 * b2 - a2 * b1
        if det == 0:
            return None
        px = Fraction(c1 * b2 - c2 * b1, det)
        py = Fraction(a1 * c2 - a2 * c1, det)
        return (px, py)

    def on_seg(pt: tuple[Fraction, Fraction], seg: tuple[int, int, int, int]) -> bool:
        px, py = pt
        x1, y1, x2, y2 = seg
        return (
            min(x1, x2) <= px <= max(x1, x2)
            and min(y1, y2) <= py <= max(y1, y2)
            and (px - x1) * (y2 - y1) == (py - y1) * (x2 - x1)
        )

    lines = [line_key(s) for s in segs]
    vertex_set: set[tuple[Fraction, Fraction]] = set()
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            pt = intersect_lines(lines[i], lines[j])
            if pt is not None and on_seg(pt, segs[i]) and on_seg(pt, segs[j]):
                vertex_set.add(pt)

    vertices = sorted(vertex_set)
    v_count = len(vertices)
    if v_count < 3:
        return "0\n"

    line_segs: dict[tuple[int, int, int], list[tuple[int, int, int, int]]] = {}
    for seg, lk in zip(segs, lines):
        line_segs.setdefault(lk, []).append(seg)

    adj_mask = [0] * v_count

    for lk, group in line_segs.items():
        a, b, c = lk
        use_x = (b != 0)

        def coord(pt: tuple[Fraction, Fraction]) -> Fraction:
            return pt[0] if use_x else pt[1]

        intervals = []
        for x1, y1, x2, y2 in group:
            p1 = Fraction(x1 if use_x else y1)
            p2 = Fraction(x2 if use_x else y2)
            intervals.append((min(p1, p2), max(p1, p2)))
        intervals.sort()
        merged: list[tuple[Fraction, Fraction]] = []
        for lo, hi in intervals:
            if merged and lo <= merged[-1][1]:
                if hi > merged[-1][1]:
                    merged[-1] = (merged[-1][0], hi)
            else:
                merged.append((lo, hi))

        on_this_line = [
            idx for idx, pt in enumerate(vertices) if a * pt[0] + b * pt[1] == c
        ]

        for lo, hi in merged:
            in_interval = [
                idx for idx in on_this_line if lo <= coord(vertices[idx]) <= hi
            ]
            bits = 0
            for idx in in_interval:
                bits |= 1 << idx
            for idx in in_interval:
                adj_mask[idx] |= bits & ~(1 << idx)

    triple_sum = 0
    for u in range(v_count):
        ux, uy = vertices[u]
        neighbors = adj_mask[u]
        while neighbors:
            lsb = neighbors & -neighbors
            v = lsb.bit_length() - 1
            neighbors ^= lsb
            if v <= u:
                continue
            vx, vy = vertices[v]
            dx_uv = vx - ux
            dy_uv = vy - uy
            candidates = (adj_mask[u] & adj_mask[v]) >> (v + 1)
            w = v + 1
            while candidates:
                c_lsb = candidates & -candidates
                shift = c_lsb.bit_length() - 1
                w = v + 1 + shift
                candidates ^= c_lsb
                wx, wy = vertices[w]
                if dx_uv * (wy - uy) != dy_uv * (wx - ux):
                    triple_sum += 1

    return f"{triple_sum}\n"


def format_case(segments: list[tuple[int, int, int, int]]) -> str:
    lines = [str(len(segments))]
    for x1, y1, x2, y2 in segments:
        lines.append(f"{x1} {y1} {x2} {y2}")
    return "\n".join(lines) + "\n"


def make_tangent_circle_case(count: int, cx: float = 500.0, cy: float = 500.0, radius: float = 200.0) -> list[tuple[int, int, int, int]]:
    segments = []
    used_slopes: set[tuple[int, int]] = set()
    index = 0
    while len(segments) < count:
        angle = 0.05 + index * (math.pi / 2.2) / max(count + 4, 1)
        index += 1
        nx = math.cos(angle)
        ny = math.sin(angle)
        dx = -ny
        dy = nx
        px = cx + radius * nx
        py = cy + radius * ny
        p1x = int(round(px - 420.0 * dx))
        p1y = int(round(py - 420.0 * dy))
        p2x = int(round(px + 420.0 * dx))
        p2y = int(round(py + 420.0 * dy))
        while not (0 <= p1x <= 1000 and 0 <= p1y <= 1000 and 0 <= p2x <= 1000 and 0 <= p2y <= 1000):
            scale = 0.95
            p1x = int(round(px + (p1x - px) * scale))
            p1y = int(round(py + (p1y - py) * scale))
            p2x = int(round(px + (p2x - px) * scale))
            p2y = int(round(py + (p2y - py) * scale))
        sx = p2x - p1x
        sy = p2y - p1y
        if sx == 0 and sy == 0:
            continue
        g = math.gcd(sx, sy)
        sx //= g
        sy //= g
        if sx < 0 or (sx == 0 and sy < 0):
            sx = -sx
            sy = -sy
        if (sx, sy) in used_slopes:
            continue
        used_slopes.add((sx, sy))
        segments.append((p1x, p1y, p2x, p2y))
    return segments


def extend_to_box(x0: int, y0: int, dx: int, dy: int) -> tuple[int, int, int, int]:
    g = math.gcd(dx, dy)
    dx //= g
    dy //= g
    t_min = -10000
    t_max = 10000
    if dx > 0:
        t_min = max(t_min, -x0 // dx if (-x0) % dx == 0 else (-x0) // dx + 1)
        t_max = min(t_max, (1000 - x0) // dx)
    elif dx < 0:
        t_min = max(t_min, (1000 - x0) // dx if (1000 - x0) % dx == 0 else (1000 - x0) // dx + 1)
        t_max = min(t_max, -x0 // dx)
    if dy > 0:
        t_min = max(t_min, -y0 // dy if (-y0) % dy == 0 else (-y0) // dy + 1)
        t_max = min(t_max, (1000 - y0) // dy)
    elif dy < 0:
        t_min = max(t_min, (1000 - y0) // dy if (1000 - y0) % dy == 0 else (1000 - y0) // dy + 1)
        t_max = min(t_max, -y0 // dy)
    x1 = x0 + t_min * dx
    y1 = y0 + t_min * dy
    x2 = x0 + t_max * dx
    y2 = y0 + t_max * dy
    assert 0 <= x1 <= 1000 and 0 <= y1 <= 1000
    assert 0 <= x2 <= 1000 and 0 <= y2 <= 1000
    return (x1, y1, x2, y2)


def make_full_clique_20() -> list[tuple[int, int, int, int]]:
    cx, cy = 500.0, 500.0
    radius = 120.0
    chosen = []
    seen_dirs: set[tuple[int, int]] = set()
    for index in range(20):
        angle = 0.08 + index * (math.pi / 3.0) / 19.0
        nx = math.cos(angle)
        ny = math.sin(angle)
        px = cx + radius * nx
        py = cy + radius * ny
        p0x = int(round(px))
        p0y = int(round(py))
        dx = -int(round(100.0 * ny))
        dy = int(round(100.0 * nx))
        while True:
            g = math.gcd(dx, dy)
            ux, uy = dx // g, dy // g
            if ux < 0 or (ux == 0 and uy < 0):
                ux, uy = -ux, -uy
            if (ux, uy) not in seen_dirs:
                seen_dirs.add((ux, uy))
                break
            dy += 1
        chosen.append(extend_to_box(p0x, p0y, dx, dy))
    return chosen


def main() -> None:
    suite = Suite(
        "STRAZA",
        oracle,
        HERE,
        level=2,
        max_input_bytes=403,
        max_output_bytes=5,
    )

    sample1 = format_case([
        (0, 0, 1, 0),
        (0, 0, 0, 1),
        (1, 0, 1, 1),
        (0, 1, 1, 1),
        (0, 0, 1, 1),
        (1, 0, 0, 1),
    ])
    sample2 = format_case([
        (5, 1, 7, 1),
        (1, 1, 5, 1),
        (4, 0, 4, 4),
        (7, 0, 3, 4),
    ])
    sample3 = format_case([
        (2, 2, 3, 2),
        (3, 2, 3, 3),
        (3, 3, 2, 3),
    ])
    assert oracle(sample1) == "8\n"
    assert oracle(sample2) == "1\n"
    assert oracle(sample3) == "0\n"

    suite.add("01_sample", "sample1", sample1, expected="8\n")
    suite.add("01_sample", "sample2", sample2, expected="1\n")
    suite.add("01_sample", "sample3", sample3, expected="0\n")

    suite.add("02_tiny", "single_point", format_case([(5, 5, 5, 5)]), expected="0\n")
    suite.add("02_tiny", "single_seg", format_case([(0, 0, 10, 0)]), expected="0\n")
    suite.add("02_tiny", "two_crossing", format_case([(0, 0, 2, 2), (0, 2, 2, 0)]), expected="0\n")
    suite.add("02_tiny", "minimal_triangle", format_case([(0, 0, 1, 0), (0, 0, 0, 1), (1, 0, 0, 1)]), expected="1\n")
    suite.add("02_tiny", "all_degenerate", format_case([(1, 1, 1, 1), (2, 2, 2, 2), (3, 3, 3, 3)]), expected="0\n")

    suite.add("03_boundary", "corner_zero_triangle", format_case([
        (0, 0, 1000, 0),
        (0, 0, 0, 1000),
        (1000, 0, 0, 1000),
    ]), expected="1\n")
    suite.add("03_boundary", "corner_1000_triangle", format_case([
        (1000, 1000, 999, 1000),
        (1000, 1000, 1000, 999),
        (999, 1000, 1000, 999),
    ]), expected="1\n")
    suite.add("03_boundary", "touching_at_endpoint", format_case([
        (0, 0, 500, 0),
        (500, 0, 1000, 0),
        (0, 0, 500, 500),
        (1000, 0, 500, 500),
    ]), expected="1\n")
    suite.add("03_boundary", "unit_gap_unmerged", format_case([
        (0, 0, 499, 0),
        (501, 0, 1000, 0),
        (0, 0, 500, 500),
        (1000, 0, 500, 500),
    ]), expected="0\n")
    suite.add("03_boundary", "reversed_endpoints", format_case([
        (1000, 0, 0, 0),
        (0, 1000, 0, 0),
        (0, 1000, 1000, 0),
    ]), expected="1\n")

    suite.add("04_structured", "all_duplicate_seg", format_case([(0, 0, 10, 10)] * 20), expected="0\n")
    suite.add("04_structured", "parallel_grid_4x4", format_case(
        [(0, y * 10, 100, y * 10) for y in range(4)] +
        [(x * 10, 0, x * 10, 100) for x in range(4)]
    ), expected="0\n")
    suite.add("04_structured", "triangle_plus_duplicates", format_case(
        [(0, 0, 10, 0)] * 6 + [(0, 0, 0, 10)] * 6 + [(10, 0, 0, 10)] * 8
    ), expected="1\n")
    suite.add("04_structured", "collinear_chain_20", format_case(
        [(i * 10, i * 10, (i + 1) * 10, (i + 1) * 10) for i in range(18)] +
        [(0, 0, 180, 0), (180, 0, 180, 180)]
    ), expected="1\n")
    suite.add("04_structured", "grid_with_diagonals", format_case([
        (0, 0, 3, 0), (0, 1, 3, 1), (0, 2, 3, 2), (0, 3, 3, 3),
        (0, 0, 0, 3), (1, 0, 1, 3), (2, 0, 2, 3), (3, 0, 3, 3),
        (0, 0, 3, 3), (0, 3, 3, 0),
    ]))

    star_20 = format_case([
        (500, 500, 500 + int(round(400 * math.cos(2 * math.pi * i / 20))),
         500 + int(round(400 * math.sin(2 * math.pi * i / 20))))
        for i in range(20)
    ])
    suite.add("05_adversarial", "concurrent_star_20", star_20, expected="0\n")
    full_cross_20 = make_full_clique_20()
    clique_text = format_case(full_cross_20)
    clique_ans = oracle(clique_text)
    assert int(clique_ans.strip()) == 1140, f"expected 1140 triangles, got {clique_ans}"
    suite.add("05_adversarial", "near_concurrent_miss", format_case([
        (0, 0, 1000, 1000),
        (0, 1000, 1000, 0),
        (499, 0, 500, 1000),
    ]))
    suite.add("05_adversarial", "overlapping_subsegments", format_case([
        (0, 0, 600, 0),
        (200, 0, 800, 0),
        (400, 0, 1000, 0),
        (100, 0, 500, 400),
        (900, 0, 500, 400),
        (0, 0, 500, 400),
        (1000, 0, 500, 400),
    ]))

    def make_random_block(rng, _per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            n = rng.randint(3, 20)
            segs = [
                (rng.randint(0, 1000), rng.randint(0, 1000),
                 rng.randint(0, 1000), rng.randint(0, 1000))
                for _ in range(n)
            ]
        elif mode == 1:
            n = rng.randint(5, 20)
            segs = [
                (rng.randint(0, 8), rng.randint(0, 8),
                 rng.randint(0, 8), rng.randint(0, 8))
                for _ in range(n)
            ]
        elif mode == 2:
            n = rng.randint(6, 20)
            segs = []
            for _ in range(n):
                if rng.random() < 0.5:
                    y = rng.randint(0, 5) * 10
                    x1 = rng.randint(0, 10) * 10
                    x2 = rng.randint(0, 10) * 10
                    segs.append((x1, y, x2, y))
                else:
                    x1 = rng.randint(0, 10) * 10
                    y1 = rng.randint(0, 10) * 10
                    x2 = rng.randint(0, 10) * 10
                    y2 = rng.randint(0, 10) * 10
                    segs.append((x1, y1, x2, y2))
        else:
            n = 20
            segs = [
                (rng.randint(0, 1000), rng.randint(0, 1000),
                 rng.randint(0, 1000), rng.randint(0, 1000))
                for _ in range(n)
            ]
        return format_case(segs)

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    exh_idx = 0
    edge_pool = [(0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 1)]
    for mask in range(1, 1 << len(edge_pool)):
        chosen = [edge_pool[b] for b in range(len(edge_pool)) if (mask >> b) & 1]
        if len(chosen) >= 1 and mask in (1, 3, 7, 11, 13, 14, 15, 19, 21, 23, 27, 29, 30, 31):
            suite.add("07_exhaustive", f"mask_{mask:02d}", format_case(chosen))
            exh_idx += 1

    max_in_segs = [(1000, 1000, 1000, 1000)] * 20
    max_in_text = format_case(max_in_segs)
    assert len(max_in_text) == 403, f"got {len(max_in_text)}"
    suite.add("08_max_input", "all_1000_deg", max_in_text, expected="0\n")

    suite.add("09_max_output", "full_clique_1140", clique_text, expected="1140\n")

    suite.add(
        "10_format",
        "extra_blank_lines_spaces",
        "  4 \n\n  5   1\t7   1 \n 1 1   5 1\n\n  4 0 4 4  \n   7 0  3 4\n\n",
        expected="1\n",
    )

    suite.add("11_state", "repeated_sample_shape", format_case([
        (10, 10, 20, 10),
        (10, 10, 10, 20),
        (20, 10, 20, 20),
        (10, 20, 20, 20),
        (10, 10, 20, 20),
        (20, 10, 10, 20),
    ]), expected="8\n")

    suite.add("12_numeric", "int64_cramer_large", format_case([
        (0, 0, 999, 1000),
        (1, 0, 1000, 999),
        (0, 1000, 1000, 0),
        (0, 999, 999, 0),
        (0, 500, 1000, 500),
    ]))
    suite.add("12_numeric", "max_det_cross", format_case([
        (0, 0, 1000, 999),
        (0, 999, 1000, 0),
        (0, 1, 999, 1000),
        (1000, 1, 1, 1000),
        (500, 0, 500, 1000),
    ]))

    suite.add("13_long_run", "twenty_dense_segments", format_case(make_tangent_circle_case(20, 500.0, 500.0, 120.0)))

    suite.add("14_extreme", "twenty_full_box_cross", format_case(
        [(0, i * 60, 1000, 1000 - i * 40) for i in range(10)] +
        [(i * 40, 0, 1000 - i * 60, 1000) for i in range(10)]
    ))

    envelope_text = (
        "0004\r\n"
        "\t0005\t0001   0007\t0001   \r\n"
        "\r\n"
        "  0001  0001\t0005  0001\r\n"
        "0004 0000 0004 0004\r\n"
        "0007\t0000 0003\t0004   "
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", envelope_text, expected="1\n", raw=True)

    suite.skip(
        "16_recursion",
        "The statement has N <= 20 segments and no tree, graph path, or recursive nesting; the solver uses flat loops only.",
    )
    suite.skip(
        "17_memory",
        "The statement caps N at 20 segments with coordinates in [0, 1000], so working memory stays within a few kilobytes.",
    )

    suite.add("18_precision", "nearly_concurrent_triple", format_case([
        (0, 0, 1000, 999),
        (0, 999, 1000, 0),
        (500, 0, 501, 1000),
    ]), expected="1\n")
    suite.add("18_precision", "exact_concurrent_half_int", format_case([
        (0, 0, 1000, 999),
        (0, 999, 1000, 0),
        (500, 0, 500, 1000),
    ]), expected="0\n")
    suite.add("18_precision", "nearly_parallel_pair", format_case([
        (0, 0, 1000, 1),
        (0, 0, 999, 1),
        (500, 0, 500, 10),
    ]))
    suite.add("18_precision", "tiny_fraction_inside", format_case([
        (0, 0, 999, 1000),
        (0, 1000, 1000, 0),
        (499, 0, 500, 1000),
        (500, 0, 499, 1000),
    ]))

    suite.add("19_collision", "same_slope_family", format_case(
        [(0, i * 20, 1000, 500 + i * 20) for i in range(10)] +
        [(i * 20, 0, 500 + i * 20, 1000) for i in range(5)] +
        [(0, 600 + i * 40, 1000, 200 + i * 40) for i in range(5)]
    ))
    suite.add("19_collision", "concurrent_hub_plus_chords", format_case(
        [(500, 500, 500 + int(round(300 * math.cos(i))), 500 + int(round(300 * math.sin(i)))) for i in range(15)] +
        [(200, 600, 800, 600), (200, 400, 800, 400), (600, 200, 600, 800), (400, 200, 400, 800), (300, 300, 700, 700)]
    ))

    suite.add("20_heuristic_trap", "point_cannot_bridge_gap", format_case([
        (0, 0, 4, 0),
        (5, 0, 5, 0),
        (6, 0, 10, 0),
        (0, 0, 5, 5),
        (10, 0, 5, 5),
    ]), expected="0\n")
    suite.add("20_heuristic_trap", "cross_cannot_bridge_gap", format_case([
        (0, 0, 4, 0),
        (6, 0, 10, 0),
        (5, 0, 5, 10),
        (0, 0, 5, 5),
        (10, 0, 5, 5),
    ]), expected="0\n")
    suite.add("20_heuristic_trap", "triple_concurrent_lines", format_case([
        (0, 0, 10, 10),
        (0, 10, 10, 0),
        (5, 0, 5, 10),
    ]), expected="0\n")
    suite.add("20_heuristic_trap", "non_integer_vertices_only", format_case([
        (0, 0, 1, 1),
        (0, 1, 1, 0),
        (0, 0, 2, 1),
        (0, 1, 2, 0),
    ]))
    suite.add("20_heuristic_trap", "merge_three_collinear_pieces", format_case([
        (0, 0, 3, 0),
        (3, 0, 7, 0),
        (7, 0, 10, 0),
        (1, 0, 5, 4),
        (9, 0, 5, 4),
    ]), expected="1\n")

    report = suite.write()
    print(
        f"STRAZA suite written: level={report['suite_level']} "
        f"cases={report['case_count']} unique={report['unique_inputs']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
