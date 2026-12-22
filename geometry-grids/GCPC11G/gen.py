#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

TWO_PI = 2.0 * math.pi
SAMPLE_INPUT = """3
3
2 2 1
8 2 1
5 6 1
2
6 4 2
2 4 1
4
2 2 2
6 1 1
5 5 2
1 6 1
"""


def norm_angle(angle: float) -> float:
    angle %= TWO_PI
    if angle < 0.0:
        angle += TWO_PI
    return angle


def oracle_case(circles: list[tuple[int, int, int]]) -> float:
    kept: list[tuple[int, int, int]] = []
    count = len(circles)
    for i in range(count):
        xi, yi, ri = circles[i]
        contained = False
        for j in range(count):
            if i == j:
                continue
            xj, yj, rj = circles[j]
            if rj >= ri:
                dx = xi - xj
                dy = yi - yj
                if dx * dx + dy * dy <= (rj - ri) * (rj - ri):
                    if rj > ri or j < i:
                        contained = True
                        break
        if not contained:
            kept.append((xi, yi, ri))
    if not kept:
        return 0.0
    if len(kept) == 1:
        return TWO_PI * kept[0][2]

    m = len(kept)
    start_idx = 0
    best_support = -1e300
    best_y = -1e300
    for i, (xi, yi, ri) in enumerate(kept):
        sup = xi + ri
        if sup > best_support or (sup == best_support and yi > best_y):
            best_support = sup
            best_y = yi
            start_idx = i

    def next_tangent(cur_idx: int, cur_theta: float) -> tuple[int, float, float, float]:
        xi, yi, ri = kept[cur_idx]
        best_delta = TWO_PI + 1.0
        best_len = -1.0
        best_next = cur_idx
        best_theta = cur_theta
        for j in range(m):
            if j == cur_idx:
                continue
            xj, yj, rj = kept[j]
            dx = xj - xi
            dy = yj - yi
            dist_sq = dx * dx + dy * dy
            dr = ri - rj
            if dist_sq <= dr * dr:
                continue
            dist = math.sqrt(dist_sq)
            ratio = dr / dist
            if ratio > 1.0:
                ratio = 1.0
            elif ratio < -1.0:
                ratio = -1.0
            theta = norm_angle(math.atan2(dy, dx) - math.acos(ratio))
            delta = norm_angle(theta - cur_theta)
            if delta > TWO_PI - 1e-11:
                delta = 0.0
            tang_len = math.sqrt(max(0.0, dist_sq - dr * dr))
            if delta < best_delta - 1e-11 or (abs(delta - best_delta) <= 1e-11 and tang_len > best_len):
                best_delta = delta
                best_len = tang_len
                best_next = j
                best_theta = theta
        return best_next, best_theta, best_delta, best_len

    cur_idx = start_idx
    cur_theta = 0.0
    total_perimeter = 0.0
    total_sweep = 0.0
    first_edge: tuple[int, float] | None = None
    for _ in range(4 * m + 16):
        nxt_idx, nxt_theta, delta, tang_len = next_tangent(cur_idx, cur_theta)
        if first_edge is None:
            first_edge = (cur_idx, nxt_theta)
            total_perimeter += kept[cur_idx][2] * delta + tang_len
            total_sweep += delta
            cur_idx = nxt_idx
            cur_theta = nxt_theta
            continue
        rem = TWO_PI - total_sweep
        if cur_idx == first_edge[0] and rem <= delta + 1e-9 and total_sweep > 1e-7:
            total_perimeter += kept[cur_idx][2] * max(0.0, rem)
            break
        total_perimeter += kept[cur_idx][2] * delta + tang_len
        total_sweep += delta
        cur_idx = nxt_idx
        cur_theta = nxt_theta
        if total_sweep >= TWO_PI - 1e-9 and cur_idx == start_idx:
            break
    return total_perimeter


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    lines: list[str] = []
    for _ in range(case_count):
        n = int(tokens[pos])
        pos += 1
        circles: list[tuple[int, int, int]] = []
        for _ in range(n):
            x = int(tokens[pos])
            y = int(tokens[pos + 1])
            r = int(tokens[pos + 2])
            pos += 3
            circles.append((x, y, r))
        lines.append(f"{oracle_case(circles):.10f}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def is_disjoint(circles: list[tuple[int, int, int]], cand: tuple[int, int, int]) -> bool:
    cx, cy, cr = cand
    for x, y, r in circles:
        dx = x - cx
        dy = y - cy
        lim = r + cr
        if dx * dx + dy * dy <= lim * lim:
            return False
    return True


def is_non_touching(circles: list[tuple[int, int, int]], cand: tuple[int, int, int]) -> bool:
    cx, cy, cr = cand
    for x, y, r in circles:
        dx = x - cx
        dy = y - cy
        dist_sq = dx * dx + dy * dy
        s = r + cr
        d = abs(r - cr)
        if d * d <= dist_sq <= s * s:
            return False
    return True


def random_case(rng: random.Random, n: int, coord_lim: int = 100, r_lim: int = 20) -> list[tuple[int, int, int]]:
    circles: list[tuple[int, int, int]] = []
    attempts = 0
    while len(circles) < n and attempts < 4000:
        attempts += 1
        x = rng.randint(-coord_lim, coord_lim)
        y = rng.randint(-coord_lim, coord_lim)
        r = rng.randint(1, r_lim)
        if is_disjoint(circles, (x, y, r)):
            circles.append((x, y, r))
    if not circles:
        circles.append((0, 0, rng.randint(1, r_lim)))
    return circles


def format_cases(cases: list[list[tuple[int, int, int]]], sep: str = "\n", eol: str = "\n", trailing: bool = True) -> str:
    parts = [f"{len(cases)}"]
    for circles in cases:
        parts.append(f"{len(circles)}")
        for x, y, r in circles:
            parts.append(f"{x} {y} {r}")
    body = eol.join(parts)
    if sep != "\n":
        body = body.replace("\n", sep)
    return body + (eol if trailing else "")


def grid_25_negative() -> list[tuple[int, int, int]]:
    coords = [-100, -79, -58, -37, -16]
    return [(x, y, 10) for x in coords for y in coords]


def ring_25(shift_x: int = 0, shift_y: int = 0, radius_base: int = 2) -> list[tuple[int, int, int]]:
    circles: list[tuple[int, int, int]] = []
    for k in range(25):
        ang = TWO_PI * k / 25.0
        x = int(round(shift_x + 90.0 * math.cos(ang)))
        y = int(round(shift_y + 90.0 * math.sin(ang)))
        r = radius_base + (k % 5)
        x = max(-100, min(100, x))
        y = max(-100, min(100, y))
        cand = (x, y, r)
        if is_disjoint(circles, cand):
            circles.append(cand)
    return circles


def ring_25_strict() -> list[tuple[int, int, int]]:
    circles: list[tuple[int, int, int]] = []
    for k in range(25):
        ang = TWO_PI * k / 25.0
        x = int(round(92.0 * math.cos(ang)))
        y = int(round(92.0 * math.sin(ang)))
        r = 2 + (k % 6)
        assert is_disjoint(circles, (x, y, r))
        circles.append((x, y, r))
    return circles


def max_perimeter_case() -> list[tuple[int, int, int]]:
    return [(-100, -100, 99), (100, -100, 99), (100, 100, 99), (-100, 100, 99)]


def max_input_case_25() -> list[tuple[int, int, int]]:
    circles = grid_25_negative()[:-1]
    circles.append((100, 100, 100))
    return circles


def run_asserts() -> None:
    assert abs(oracle_case([(2, 2, 1), (8, 2, 1), (5, 6, 1)]) - (16.0 + TWO_PI)) < 1e-11
    assert abs(oracle_case([(6, 4, 2), (2, 4, 1)]) - (2.0 * math.sqrt(15.0) + 4.0 * math.pi - 2.0 * math.acos(0.25))) < 1e-11
    assert abs(oracle_case([(0, 0, 10)]) - 20.0 * math.pi) < 1e-11
    assert abs(oracle_case([(-100, -100, 99), (100, -100, 99), (100, 100, 99), (-100, 100, 99)]) - (800.0 + 198.0 * math.pi)) < 1e-11


def build_suite() -> None:
    run_asserts()
    max_in_bytes = len(format_cases([max_input_case_25() for _ in range(100)]).encode("utf-8"))
    max_out_bytes = len(oracle(format_cases([max_perimeter_case() for _ in range(100)])).encode("utf-8"))
    suite = Suite(
        "GCPC11G",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "single_unit", format_cases([[(0, 0, 1)]]))
    suite.add("02_tiny", "single_neg_max", format_cases([[(-100, -100, 100)]]))
    suite.add("02_tiny", "two_equal", format_cases([[(-1, 0, 1), (2, 0, 1)]]))
    suite.add("02_tiny", "nested_pair", format_cases([[(0, 0, 10), (1, 1, 2)]]))

    suite.add("03_boundary", "extremes", format_cases([
        [(100, 100, 100)],
        [(-100, -100, 1)],
        [(100, -100, 1), (-100, 100, 1)],
        [(-100, -100, 99), (100, -100, 99), (100, 100, 99), (-100, 100, 99)],
        [(-100, 0, 99), (100, 0, 99)],
        [(0, -100, 99), (0, 100, 99)],
    ]))
    suite.add("03_boundary", "near_touch_gap1", format_cases([
        [(0, 0, 10), (21, 0, 10)],
        [(0, 0, 100), (100, 100, 41)],
        [(-100, -100, 50), (-100, 1, 50)],
    ]))

    suite.add("04_structured", "collinear_h", format_cases([[(x, 0, 2) for x in range(-90, 91, 10)]]))
    suite.add("04_structured", "collinear_v", format_cases([[(0, y, 2) for y in range(-90, 91, 10)]]))
    suite.add("04_structured", "collinear_diag", format_cases([[(k * 8, k * 8, 2) for k in range(-12, 13)]]))
    suite.add("04_structured", "collinear_grow", format_cases([
        [(-90, 0, 1), (-80, 0, 3), (-60, 0, 6), (-30, 0, 10), (20, 0, 15), (90, 0, 20)],
    ]))
    suite.add("04_structured", "grid_5x5", format_cases([grid_25_negative()]))
    suite.add("04_structured", "nested_concentric", format_cases([[(0, 0, r) for r in range(1, 26)]]))

    suite.add("05_adversarial", "ring_25_all_hull", format_cases([ring_25_strict()]))
    suite.add("05_adversarial", "repeated_revisit", format_cases([
        [(0, 0, 50), (55, 0, 4), (-55, 0, 4), (0, 55, 4), (0, -55, 4)],
        [(0, 0, 40), (60, 0, 15), (-60, 0, 15), (0, 60, 15), (0, -60, 15)],
        [(0, 0, 30), (35, 35, 18), (-35, 35, 18), (-35, -35, 18), (35, -35, 18)],
    ]))
    suite.add("05_adversarial", "shared_outer_tangent", format_cases([
        [(-50, 1, 1), (0, 2, 2), (50, 3, 3), (0, -40, 10)],
        [(-80, 0, 5), (-40, 0, 10), (0, 0, 15), (40, 0, 20), (80, 0, 25)],
    ]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        cases: list[list[tuple[int, int, int]]] = []
        for idx in range(per_seed):
            n = rng.randint(1, 25)
            r_lim = 5 if idx % 3 == 0 else (15 if idx % 3 == 1 else 40)
            coord_lim = 20 if idx % 4 == 0 else 100
            cases.append(random_case(rng, n, coord_lim=coord_lim, r_lim=r_lim))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=25)

    def make_exhaustive() -> list[tuple[str, str]]:
        items: list[tuple[str, str]] = []
        triples = [
            [(0, 0, 1), (3, 0, 1), (0, 3, 1)],
            [(0, 0, 1), (4, 0, 2), (0, 4, 2)],
            [(0, 0, 2), (4, 0, 1), (0, 4, 1)],
            [(-3, -3, 1), (3, -3, 1), (0, 3, 2)],
            [(-5, 0, 1), (0, 0, 2), (5, 0, 1)],
        ]
        for idx, base in enumerate(triples):
            items.append((f"tri_{idx}", format_cases([base])))
        for dx, dy in itertools.product((3, 5, 7), (0, 3, 5)):
            for r1, r2 in ((1, 1), (1, 2), (2, 1)):
                if dx * dx + dy * dy > (r1 + r2) * (r1 + r2):
                    items.append((
                        f"pair_{dx}_{dy}_{r1}_{r2}",
                        format_cases([[(0, 0, r1), (dx, dy, r2)]]),
                    ))
        return items[:12]

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_100x25", format_cases([max_input_case_25() for _ in range(100)]))
    suite.add("09_max_output", "max_100_perim", format_cases([max_perimeter_case() for _ in range(100)]))

    suite.add(
        "10_format",
        "blanks_and_spaces",
        "3\n\n  3 \n 2   2   1 \n 8 2 1\n5 6 1\n\n\n2\n6\t4\t2\n2 4 1\n\n1\n 0  0  5 \n",
    )
    suite.add(
        "10_format",
        "crlf_cases",
        "2\r\n3\r\n2 2 1\r\n8 2 1\r\n5 6 1\r\n1\r\n-5 7 3\r\n",
        raw=True,
        expected=oracle("2\n3\n2 2 1\n8 2 1\n5 6 1\n1\n-5 7 3\n"),
    )

    state_block = [
        [(0, 0, 100)],
        [(0, 0, 1)],
        ring_25_strict(),
        [(0, 0, 1)],
        max_perimeter_case(),
        [(10, -10, 2), (20, -10, 3)],
        ring_25_strict(),
        [(0, 0, 100)],
    ]
    suite.add("11_state", "mixed_repeats", format_cases(state_block * 5))

    suite.add("12_numeric", "int_limits_and_signs", format_cases([
        [(-100, -100, 100)],
        [(-100, 100, 100)],
        [(100, -100, 100)],
        [(100, 100, 100)],
        [(-100, -100, 99), (100, 100, 99)],
        [(-100, 100, 99), (100, -100, 99)],
        [(-100, -100, 1), (100, 100, 1)],
        [(-100, -100, 100), (100, 100, 100)],
    ]))

    suite.add("13_long_run", "100x_ring25", format_cases([ring_25_strict() for _ in range(100)]))
    suite.add("14_extreme", "max_cases_mixed_hull", format_cases(
        [ring_25_strict() if i % 2 == 0 else max_input_case_25() for i in range(100)]
    ))

    envelope_text = "003\t\r\n\r\n0003  \r\n  +2\t002  01\r\n08  +2\t+1\r\n5  6  001\r\n\n02\r\n006 4 02\r\n2 04 1\r\n1\r\n-0010 +0020 0003"
    suite.add(
        "15_envelope",
        "no_eof_nl_leading_zeros_tabs_crlf",
        envelope_text,
        raw=True,
        expected=oracle(envelope_text),
    )

    suite.skip(
        "16_recursion",
        "No recursive structure exists in GCPC11G: each test case is an independent flat list of at most 25 circles and the solution uses only flat loops.",
    )
    suite.skip(
        "17_memory",
        "Maximum legal input is at most 25 circles across 100 cases (under 36 KB total), so fixed arrays need only a few kilobytes against the 1536 MB limit.",
    )

    suite.add("18_precision", "grazing_and_tiny", format_cases([
        [(0, 0, 100), (100, 100, 41)],
        [(0, 0, 100), (100, 100, 40)],
        [(-100, -100, 99), (100, -100, 99), (100, 100, 99), (-100, 100, 99)],
        [(0, 0, 1), (100, 0, 98)],
        [(0, 0, 1), (100, 1, 98)],
        [(-99, -99, 1), (-95, -97, 1), (99, 99, 99)],
        [(0, 0, 50), (52, 0, 1), (-52, 0, 1), (0, 52, 1), (0, -52, 1)],
        [(0, 0, 1), (2, 2, 1), (4, 4, 1), (6, 6, 1), (100, -100, 100)],
        [(0, 0, 10), (100, 0, 89), (-100, 0, 89)],
    ]))

    suite.skip(
        "19_collision",
        "The problem has no keys, strings, or hash containers; it operates purely on at most 25 integer circle triples per case.",
    )

    suite.add("20_heuristic_trap", "interior_center_large_radius", format_cases([
        [(-40, 0, 1), (40, 0, 1), (0, 30, 1), (0, -30, 1), (0, 0, 28)],
        [(-100, -100, 1), (100, -100, 1), (100, 100, 1), (-100, 100, 1), (0, 0, 99)],
        [(-60, -20, 1), (60, -20, 1), (0, 50, 1), (0, 0, 18)],
        [(-20, -20, 1), (20, -20, 1), (0, 20, 1), (0, -5, 13)],
        [(-100, 0, 1), (100, 0, 1), (0, 60, 1), (0, -60, 1), (0, 10, 48)],
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
