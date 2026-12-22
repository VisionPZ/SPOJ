#!/usr/bin/env python3
"""Level-2 challenge suite generator and certificate verifier for SPOJ ELC."""
from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """\
1
4
1.0 1.0
1.0 11.0
11.0 1.0
11.0 11.0
"""

SQRT3 = math.sqrt(3.0)
MAX_INPUT_TARGET = 2_800_000
MAX_OUTPUT_TARGET = 1_380_000


def parse_input(inp_text: str) -> list[list[tuple[float, float]]]:
    toks = inp_text.split()
    if not toks:
        raise ValueError("empty input")
    it = iter(toks)
    t = int(next(it))
    cities = []
    for _ in range(t):
        n = int(next(it))
        pts = [(float(next(it)), float(next(it))) for _ in range(n)]
        cities.append(pts)
    return cities


def verify_certificate(inp_text: str, out_text: str) -> tuple[float, int, list[float]]:
    cities = parse_input(inp_text)
    otoks = out_text.split()
    oit = iter(otoks)
    total_len = 0.0
    total_m = 0
    per_city = []
    for tc, houses in enumerate(cities):
        n = len(houses)
        try:
            m = int(next(oit))
        except StopIteration as exc:
            raise AssertionError(f"city {tc}: missing M") from exc
        if not (0 <= m <= n):
            raise AssertionError(f"city {tc}: M={m} out of [0, {n}]")
        total_m += m
        pts = list(houses)
        for j in range(m):
            try:
                sx = float(next(oit))
                sy = float(next(oit))
            except StopIteration as exc:
                raise AssertionError(f"city {tc}: missing transformer {j}") from exc
            if not (math.isfinite(sx) and math.isfinite(sy)):
                raise AssertionError(f"city {tc}: non-finite coord ({sx}, {sy})")
            if not (0.0 <= sx <= 10000.0 and 0.0 <= sy <= 10000.0):
                raise AssertionError(f"city {tc}: coord out of bounds ({sx}, {sy})")
            pts.append((sx, sy))
        try:
            k = int(next(oit))
        except StopIteration as exc:
            raise AssertionError(f"city {tc}: missing K") from exc
        max_k = (m + n) * (m + n - 1) // 2
        if not (n + m - 1 <= k <= max_k):
            raise AssertionError(f"city {tc}: K={k} out of [{n + m - 1}, {max_k}]")
        parent = list(range(n + m))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        seen = set()
        city_len = 0.0
        for eidx in range(k):
            try:
                u = int(next(oit))
                v = int(next(oit))
            except StopIteration as exc:
                raise AssertionError(f"city {tc}: missing edge {eidx}") from exc
            if not (0 <= u < n + m and 0 <= v < n + m and u != v):
                raise AssertionError(f"city {tc}: invalid edge ({u}, {v})")
            edge = (u, v) if u < v else (v, u)
            if edge in seen:
                raise AssertionError(f"city {tc}: duplicate edge {edge}")
            seen.add(edge)
            dx = pts[u][0] - pts[v][0]
            dy = pts[u][1] - pts[v][1]
            city_len += math.hypot(dx, dy)
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
        root0 = find(0)
        for i in range(1, n):
            if find(i) != root0:
                raise AssertionError(f"city {tc}: house {i} disconnected from house 0")
        per_city.append(city_len)
        total_len += city_len
    try:
        extra = next(oit)
    except StopIteration:
        return total_len, total_m, per_city
    raise AssertionError(f"unexpected extra output token: {extra!r}")


def prim_mst_edges(pts: list[tuple[float, float]]) -> list[tuple[int, int]]:
    n = len(pts)
    in_mst = [False] * n
    dist2 = [1e300] * n
    parent = [-1] * n
    dist2[0] = 0.0
    edges = []
    for _ in range(n):
        u = -1
        best = 1e300
        for i in range(n):
            if not in_mst[i] and dist2[i] < best:
                best = dist2[i]
                u = i
        in_mst[u] = True
        if parent[u] != -1:
            edges.append((parent[u], u))
        ux, uy = pts[u]
        for i in range(n):
            if not in_mst[i]:
                dx = pts[i][0] - ux
                dy = pts[i][1] - uy
                d2 = dx * dx + dy * dy
                if d2 < dist2[i]:
                    dist2[i] = d2
                    parent[i] = u
    return edges


def fast_baseline_edges(pts: list[tuple[float, float]]) -> list[tuple[int, int]]:
    n = len(pts)
    if n <= 350:
        return prim_mst_edges(pts)
    order = sorted(range(n), key=lambda i: (pts[i][0], pts[i][1]))
    return [(order[i], order[i + 1]) for i in range(n - 1)]


def baseline_oracle(inp_text: str) -> str:
    cities = parse_input(inp_text)
    out_lines = []
    for pts in cities:
        edges = fast_baseline_edges(pts)
        out_lines.append("0")
        out_lines.append(str(len(edges)))
        for u, v in edges:
            out_lines.append(f"{u} {v}")
    return "\n".join(out_lines) + "\n"


def format_case(cities: list[list[tuple[float, float]]], fmt: str = "{:.4f}") -> str:
    lines = [str(len(cities))]
    for pts in cities:
        lines.append(str(len(pts)))
        for x, y in pts:
            lines.append(f"{fmt.format(x)} {fmt.format(y)}")
    return "\n".join(lines) + "\n"


def make_grid(rows: int, cols: int, step: float = 100.0, ox: float = 0.0, oy: float = 0.0):
    return [(ox + r * step, oy + c * step) for r in range(rows) for c in range(cols)]


def make_circle(n: int, cx: float = 5000.0, cy: float = 5000.0, radius: float = 4900.0):
    return [
        (cx + radius * math.cos(2.0 * math.pi * i / n),
         cy + radius * math.sin(2.0 * math.pi * i / n))
        for i in range(n)
    ]


def make_clusters(rng: random.Random, n: int, k_clusters: int, sigma: float = 35.0):
    centers = [(rng.uniform(400.0, 9600.0), rng.uniform(400.0, 9600.0)) for _ in range(k_clusters)]
    pts = []
    for i in range(n):
        cx, cy = centers[i % k_clusters]
        x = max(0.0, min(10000.0, cx + rng.gauss(0.0, sigma)))
        y = max(0.0, min(10000.0, cy + rng.gauss(0.0, sigma)))
        pts.append((x, y))
    return pts


def known_optimal_checks(binary_path: str) -> None:
    import subprocess
    cases = [
        ("square_10x10", SAMPLE_INPUT, 10.0 * (1.0 + SQRT3), 1e-3),
        ("equilateral", format_case([[(0.0, 0.0), (100.0, 0.0), (50.0, 50.0 * SQRT3)]], "{:.6f}"), 100.0 * SQRT3, 1e-3),
        ("obtuse_120", format_case([[(50.0, 0.0), (150.0, 0.0), (0.0, 50.0 * SQRT3)]], "{:.6f}"), 200.0, 1e-3),
        ("obtuse_150", format_case([[(100.0, 0.0), (200.0, 0.0), (0.0, 10.0)]], "{:.6f}"), 100.0 + math.hypot(-100.0, 10.0), 1e-3),
        ("collinear_5", format_case([[(0.0, 0.0), (10.0, 10.0), (25.0, 25.0), (40.0, 40.0), (100.0, 100.0)]]), 100.0 * math.sqrt(2.0), 1e-3),
        ("all_same", format_case([[(50.0, 50.0)] * 4]), 0.0, 1e-6),
        ("two_groups", format_case([[(0.0, 0.0), (0.0, 0.0), (100.0, 0.0), (100.0, 0.0)]]), 100.0, 1e-6),
    ]
    for name, inp, opt_len, tol in cases:
        res = subprocess.run([binary_path], input=inp, text=True, capture_output=True, check=True)
        got_len, got_m, _ = verify_certificate(inp, res.stdout)
        if got_len > opt_len + tol:
            raise AssertionError(f"optimal check {name}: got {got_len:.6f}, optimal {opt_len:.6f}")
        print(f"opt {name}: len={got_len:.6f} opt={opt_len:.6f} M={got_m}")


def verify_directory(binary_path: str) -> None:
    import subprocess
    in_dir = ROOT / "in"
    out_dir = ROOT / "out"
    files = sorted(in_dir.glob("*.txt"))
    beat_mst_count = 0
    mst_checked = 0
    for inp_path in files:
        name = inp_path.stem
        inp_text = inp_path.read_text(encoding="utf-8")
        out_text = (out_dir / f"{name}.out").read_text(encoding="utf-8")
        base_len, _, base_cities = verify_certificate(inp_text, out_text)
        res = subprocess.run([binary_path], input=inp_text, text=True, capture_output=True, check=True)
        sol_len, sol_m, sol_cities = verify_certificate(inp_text, res.stdout)
        if sol_len > base_len + 1e-3:
            raise AssertionError(f"{name}: solution len {sol_len:.6f} > baseline {base_len:.6f}")
        cities = parse_input(inp_text)
        if all(len(c) <= 350 for c in cities):
            mst_checked += 1
            if sol_len < base_len - 1e-3:
                beat_mst_count += 1
    if beat_mst_count == 0:
        raise AssertionError("solver failed to strictly beat MST on any small/medium case")
    print(f"verify_dir OK: {len(files)} cases valid, beat exact MST on {beat_mst_count}/{mst_checked} small/medium cases")


def build_suite() -> None:
    suite = Suite(
        "ELC",
        baseline_oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "equilateral", format_case([[(0.0, 0.0), (100.0, 0.0), (50.0, 50.0 * SQRT3)]], "{:.6f}"))
    suite.add("02_tiny", "right", format_case([[(0.0, 0.0), (10.0, 0.0), (0.0, 10.0)]]))
    suite.add("02_tiny", "obtuse120", format_case([[(50.0, 0.0), (150.0, 0.0), (0.0, 50.0 * SQRT3)]], "{:.6f}"))
    suite.add("02_tiny", "collinear3", format_case([[(1.0, 2.0), (3.0, 6.0), (5.0, 10.0)]]))
    suite.add("02_tiny", "all_same3", format_case([[(42.5, 99.5)] * 3]))
    suite.add("02_tiny", "pair_plus_one", format_case([[(5.0, 5.0), (5.0, 5.0), (100.0, 50.0)]]))

    suite.add("03_boundary", "max_triangle", format_case([[(0.0, 0.0), (0.0, 10000.0), (10000.0, 0.0)]]))
    suite.add("03_boundary", "box_corners", format_case([[(0.0, 0.0), (0.0, 10000.0), (10000.0, 10000.0), (10000.0, 0.0)]]))
    suite.add("03_boundary", "fifty_tiny", format_case([
        [(i * 10.0, j * 10.0) for j in range(3)] for i in range(50)
    ]))
    suite.add("03_boundary", "zero_and_tenk", format_case([[(0.0, 0.0), (10000.0, 10000.0), (0.0, 10000.0)]]))

    suite.add("04_structured", "sorted_diag", format_case([[(i * 10.0, i * 10.0) for i in range(40)]]))
    suite.add("04_structured", "reverse_diag", format_case([[(400.0 - i * 10.0, 400.0 - i * 10.0) for i in range(40)]]))
    suite.add("04_structured", "all_equal_50", format_case([[(1234.5, 6789.0)] * 50]))
    suite.add("04_structured", "dup_pairs", format_case([[(i * 50.0, (i % 4) * 50.0) for i in range(20) for _ in range(2)]]))
    suite.add("04_structured", "grid_5x5", format_case([make_grid(5, 5, 100.0)]))
    suite.add("04_structured", "grid_10x10", format_case([make_grid(10, 10, 150.0)]))
    suite.add("04_structured", "hexagon", format_case([make_circle(6, 500.0, 500.0, 200.0)]))
    suite.add("04_structured", "dodecagon", format_case([make_circle(12, 500.0, 500.0, 200.0)]))
    suite.add("04_structured", "concentric", format_case([
        make_circle(16, 5000.0, 5000.0, 1000.0) + make_circle(16, 5000.0, 5000.0, 2500.0)
    ]))

    rng_adv = random.Random(9001)
    suite.add("05_adversarial", "circle_3000", format_case([make_circle(3000)]))
    suite.add("05_adversarial", "collinear_3000", format_case([[(i * 3.0, i * 3.0) for i in range(3000)]]))
    suite.add("05_adversarial", "vertical_3000", format_case([[(5000.0, i * 3.0) for i in range(3000)]]))
    suite.add("05_adversarial", "thin_strip_3000", format_case([
        [(rng_adv.uniform(0.0, 10000.0), rng_adv.uniform(0.0, 1e-4)) for _ in range(3000)]
    ], "{:.6f}"))
    suite.add("05_adversarial", "clusters_3000", format_case([make_clusters(rng_adv, 3000, 5, 25.0)]))
    suite.add("05_adversarial", "star_hub6", format_case([[(500.0, 500.0)] + make_circle(6, 500.0, 500.0, 200.0)]))
    suite.add("05_adversarial", "ladder_2x100", format_case([make_grid(2, 100, 50.0)]))

    def make_random_block(rng: random.Random, _per_seed: int) -> str:
        t = rng.randint(1, 5)
        cities = []
        for _ in range(t):
            mode = rng.randint(0, 3)
            n = rng.randint(3, 180)
            if mode == 0:
                pts = [(rng.uniform(0.0, 10000.0), rng.uniform(0.0, 10000.0)) for _ in range(n)]
            elif mode == 1:
                pts = make_clusters(rng, n, rng.randint(2, 6), rng.uniform(5.0, 200.0))
            elif mode == 2:
                pts = [(rng.randint(0, 20) * 100.0, rng.randint(0, 20) * 100.0) for _ in range(n)]
            else:
                pts = make_circle(n, 5000.0, 5000.0, rng.uniform(10.0, 4500.0))
            cities.append(pts)
        return format_case(cities, "{:.3f}")

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        coords = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.0, 2.0)]
        idx = 0
        for i in range(len(coords)):
            for j in range(i + 1, len(coords)):
                for k in range(j + 1, len(coords)):
                    items.append((f"tri{idx:02d}", format_case([[coords[i], coords[j], coords[k]]], "{:.1f}")))
                    idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260808)
    suite.add("08_max_input", "max_50x3000_prec", format_case([
        [(rng_max.uniform(1000.0, 9999.0), rng_max.uniform(1000.0, 9999.0)) for _ in range(3000)]
        for _ in range(50)
    ], "{:.5f}"))

    rng_out = random.Random(20260909)
    suite.add("09_max_output", "max_50x3000_steiner", format_case([
        [(rng_out.uniform(0.0, 10000.0), rng_out.uniform(0.0, 10000.0)) for _ in range(3000)]
        for _ in range(50)
    ], "{:.4f}"))

    fmt_text = (
        "\n\n  2  \n\n"
        "  4\n\n"
        "1  1\n"
        "1.   11\n"
        "  .5   1.0  \n"
        "11.0   11.0\n\n\n"
        "3\n"
        "0   0\n"
        "100  0\n"
        "50  86.60254\n\n"
    )
    suite.add("10_format", "spare_spaces_blanks", fmt_text, raw=True)

    state_cities = []
    rng_st = random.Random(777)
    for k in range(50):
        mod = k % 5
        if mod == 0:
            state_cities.append([(1.0, 1.0), (1.0, 11.0), (11.0, 1.0), (11.0, 11.0)])
        elif mod == 1:
            state_cities.append([(50.0, 50.0)] * 3)
        elif mod == 2:
            state_cities.append([(rng_st.uniform(0.0, 10000.0), rng_st.uniform(0.0, 10000.0)) for _ in range(60)])
        elif mod == 3:
            state_cities.append([(i * 2.5, i * 2.5) for i in range(40)])
        else:
            state_cities.append(make_grid(4, 4, 20.0))
    suite.add("11_state", "mixed_50", format_case(state_cities))

    num_text = (
        "4\n"
        "4\n"
        "0.0 0.0\n"
        "1e-5 0.0\n"
        "0.0 1e-5\n"
        "1.0e4 1.0e4\n"
        "3\n"
        "-0.0 +0.0\n"
        "+1.5e2 2.5e1\n"
        "5e-4 5e-4\n"
        "3\n"
        "50.0 0.0\n"
        "150.0 0.0\n"
        "0.02 86.614087\n"
        "3\n"
        "50.0 0.0\n"
        "150.0 0.0\n"
        "0.00 86.590993\n"
    )
    suite.add("12_numeric", "sci_and_angle_bounds", num_text, raw=True)

    rng_lr = random.Random(131313)
    suite.add("13_long_run", "clusters_50x3000", format_case([
        make_clusters(rng_lr, 3000, 5, 30.0) for _ in range(50)
    ], "{:.4f}"))

    rng_ex = random.Random(141414)
    extreme_cities = []
    for k in range(50):
        if k % 3 == 0:
            extreme_cities.append(
                [(0.0, 0.0), (10000.0, 10000.0)] * 200
                + [(rng_ex.uniform(0.0, 10000.0), rng_ex.uniform(0.0, 10000.0)) for _ in range(2600)]
            )
        elif k % 3 == 1:
            extreme_cities.append([(i * 3.0, 0.0) for i in range(1500)] + [(i * 3.0, 10000.0) for i in range(1500)])
        else:
            extreme_cities.append(make_clusters(rng_ex, 3000, 10, 0.05))
    suite.add("14_extreme", "combined_50x3000", format_case(extreme_cities, "{:.4f}"))

    env_text = (
        "0002\r\n"
        "003\t\r\n"
        "00001.2500\t00002.5000   \r\n"
        "00010.0000\t00002.5000\r\n"
        "00005.6250\t00010.0755\r\n"
        "00004\r\n"
        "0.0\t0.0\r\n"
        "0.0\t10.0\r\n"
        "10.0\t0.0\r\n"
        "10.0\t10.0"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, raw=True)

    spiral_pts = []
    for i in range(3000):
        ang = 0.25 * i
        r = 10.0 + 1.5 * i
        spiral_pts.append((5000.0 + r * math.cos(ang), 5000.0 + r * math.sin(ang)))
    suite.add("16_recursion", "spiral_3000", format_case([spiral_pts], "{:.4f}"))

    rng_mem = random.Random(171717)
    suite.add("17_memory", "distinct_50x3000", format_case([
        [(rng_mem.uniform(0.0, 10000.0), rng_mem.uniform(0.0, 10000.0)) for _ in range(3000)]
        for _ in range(50)
    ], "{:.4f}"))

    prec_pts = [
        (0.0, 0.0),
        (10000.0, 0.0),
        (10000.0, 1e-4),
        (0.0, 1e-4),
        (9999.9999995, 9999.9999995),
        (0.0000001, 9999.9999995),
    ]
    for k in range(20):
        ang = math.radians(119.5 + k * 0.05)
        prec_pts.append((5000.0 + 200.0 * math.cos(ang), 5000.0 + 200.0 * math.sin(ang)))
    suite.add("18_precision", "angle_and_ratio", format_case([prec_pts], "{:.7f}"))

    dup_heavy = [(100.0, 100.0)] * 2990 + [(i * 1000.0, (i % 3) * 1000.0) for i in range(1, 11)]
    thirty_clusters = [(float((i % 30) * 300), float((i % 30) * 100)) for i in range(3000)]
    suite.add("19_collision", "heavy_dups_and_clusters", format_case([dup_heavy, thirty_clusters]))

    suite.add("20_heuristic_trap", "grid_10x10_trap", format_case([make_grid(10, 10, 160.0)]))
    suite.add("20_heuristic_trap", "grid_20x20_trap", format_case([make_grid(20, 20, 160.0)]))
    suite.add("20_heuristic_trap", "square_2steiner", format_case([[(10.0, 10.0), (10.0, 22.0), (22.0, 10.0), (22.0, 22.0)]]))
    suite.add("20_heuristic_trap", "hex_plus_center", format_case([[(500.0, 500.0)] + make_circle(6, 500.0, 500.0, 300.0)]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-dir", metavar="BIN", help="Verify all cases using BIN")
    parser.add_argument("--verify-optimal", metavar="BIN", help="Assert optimal on tiny cases")
    parser.add_argument("--verify-pair", nargs=2, metavar=("INP", "OUT"), help="Verify single certificate")
    args = parser.parse_args()
    if args.verify_pair:
        inp_text = Path(args.verify_pair[0]).read_text(encoding="utf-8")
        out_text = Path(args.verify_pair[1]).read_text(encoding="utf-8")
        length, m, _ = verify_certificate(inp_text, out_text)
        print(f"OK len={length:.6f} M={m}")
        return 0
    if args.verify_optimal:
        known_optimal_checks(args.verify_optimal)
        return 0
    if args.verify_dir:
        verify_directory(args.verify_dir)
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
