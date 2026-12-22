#!/usr/bin/env python3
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

MAX_INPUT_BYTES = 180_000
MAX_OUTPUT_BYTES = 50_000

SAMPLE_INPUT = """2
5 3 2
1 1 1
3 1 1
12 9 2
3 3 2
7 5 4
"""


def solve_bruteforce(width, height, circles):
    white = 0
    for y in range(height):
        for x in range(width):
            for cx, cy, r in circles:
                dx = x - cx
                dy = y - cy
                if dx * dx + dy * dy <= r * r:
                    white += 1
                    break
    return width * height - white


def solve_sweep(width, height, circles):
    if not circles:
        return width * height
    y_min = max(0, min(cy - r for _, cy, r in circles))
    y_max = min(height - 1, max(cy + r for _, cy, r in circles))
    if y_min > y_max:
        return width * height
    if len(circles) == 1:
        cx, cy, r = circles[0]
        r2 = r * r
        white = 0
        for y in range(y_min, y_max + 1):
            dy = y - cy
            dx = math.isqrt(r2 - dy * dy)
            left = 0 if cx - dx < 0 else cx - dx
            right = width - 1 if cx + dx >= width else cx + dx
            white += right - left + 1
        return width * height - white
    prepared = [(cx, cy, r * r, max(0, cy - r), min(height - 1, cy + r)) for cx, cy, r in circles]
    prepared.sort(key=lambda item: item[3])
    isqrt = math.isqrt
    white = 0
    y = y_min
    nxt = 0
    total = len(prepared)
    active = []
    while y <= y_max:
        if not active and nxt < total and prepared[nxt][3] > y:
            y = prepared[nxt][3]
        while nxt < total and prepared[nxt][3] == y:
            active.append(prepared[nxt])
            nxt += 1
        if not active:
            y += 1
            continue
        intervals = []
        keep = []
        w_last = width - 1
        full = False
        for item in active:
            cx, cy, r2, ys, ye = item
            if ye < y:
                continue
            keep.append(item)
            if full:
                continue
            dy = y - cy
            dx = isqrt(r2 - dy * dy)
            left = cx - dx
            if left < 0:
                left = 0
            right = cx + dx
            if right > w_last:
                right = w_last
            if left == 0 and right == w_last:
                full = True
            else:
                intervals.append((left, right))
        active = keep
        if full:
            white += width
        elif intervals:
            intervals.sort()
            cur_l, cur_r = intervals[0]
            for left, right in intervals[1:]:
                if left <= cur_r + 1:
                    if right > cur_r:
                        cur_r = right
                else:
                    white += cur_r - cur_l + 1
                    cur_l = left
                    cur_r = right
            white += cur_r - cur_l + 1
        y += 1
    return width * height - white


def verify_oracle():
    assert solve_bruteforce(5, 3, [(1, 1, 1), (3, 1, 1)]) == 6
    assert solve_bruteforce(12, 9, [(3, 3, 2), (7, 5, 4)]) == 51
    assert solve_sweep(5, 3, [(1, 1, 1), (3, 1, 1)]) == 6
    assert solve_sweep(12, 9, [(3, 3, 2), (7, 5, 4)]) == 51
    assert solve_sweep(1, 1, [(0, 0, 0)]) == 0
    assert solve_sweep(20000, 20000, [(0, 0, 40000)]) == 0
    rng = random.Random(12345)
    for _ in range(25):
        w = rng.randint(1, 20)
        h = rng.randint(1, 20)
        n = rng.randint(1, 6)
        circles = [(rng.randrange(w), rng.randrange(h), rng.randint(0, 25)) for _ in range(n)]
        assert solve_bruteforce(w, h, circles) == solve_sweep(w, h, circles)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(test_count):
        width = int(tokens[pos])
        height = int(tokens[pos + 1])
        count = int(tokens[pos + 2])
        pos += 3
        circles = []
        for _ in range(count):
            cx = int(tokens[pos])
            cy = int(tokens[pos + 1])
            r = int(tokens[pos + 2])
            pos += 3
            circles.append((cx, cy, r))
        if width * height * count <= 50000:
            answer = solve_bruteforce(width, height, circles)
        else:
            answer = solve_sweep(width, height, circles)
        lines.append(str(answer))
    return "\n".join(lines) + "\n" if lines else ""


def fmt_cases(cases):
    parts = [str(len(cases))]
    for width, height, circles in cases:
        parts.append(f"{width} {height} {len(circles)}")
        for cx, cy, r in circles:
            parts.append(f"{cx} {cy} {r}")
    return "\n".join(parts) + "\n"


def make_random_block(rng, _per_seed):
    cases = []
    for idx in range(5):
        if idx == 0:
            w = rng.randint(1, 40)
            h = rng.randint(1, 40)
            n = rng.randint(1, 20)
            max_r = max(w, h) + 5
        elif idx == 1:
            w = rng.randint(1, 200)
            h = rng.randint(50, 400)
            n = rng.randint(1, 30)
            max_r = rng.randint(0, max(w, h))
        elif idx == 2:
            w = rng.randint(50, 400)
            h = rng.randint(1, 200)
            n = rng.randint(1, 30)
            max_r = rng.randint(0, 50)
        elif idx == 3:
            w = rng.randint(100, 1000)
            h = rng.randint(100, 1000)
            n = rng.randint(1, 40)
            max_r = rng.randint(0, 300)
        else:
            w = rng.randint(500, 2000)
            h = rng.randint(500, 2000)
            n = rng.randint(1, 50)
            max_r = rng.randint(0, 1500)
        circles = [(rng.randrange(w), rng.randrange(h), rng.randint(0, max_r)) for _ in range(n)]
        cases.append((w, h, circles))
    return fmt_cases(cases)


def make_exhaustive():
    items = []
    for w in (1, 2, 3):
        for h in (1, 2, 3):
            cases = []
            for cx in range(w):
                for cy in range(h):
                    for r in (0, 1, 2):
                        cases.append((w, h, [(cx, cy, r)]))
            items.append((f"grid_{w}x{h}", fmt_cases(cases)))
    return items


def main():
    verify_oracle()
    suite = Suite(
        "CIRCSCR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_1x1_r0", fmt_cases([(1, 1, [(0, 0, 0)])]))
    suite.add("02_tiny", "min_1x1_rmax", fmt_cases([(1, 1, [(0, 0, 40000)])]))
    suite.add("02_tiny", "strips", fmt_cases([
        (1, 2, [(0, 0, 0)]),
        (2, 1, [(1, 0, 0)]),
        (1, 5, [(0, 2, 1), (0, 4, 0)]),
        (5, 1, [(0, 0, 2), (4, 0, 0)]),
        (2, 2, [(0, 0, 1), (1, 1, 1)]),
    ]))

    suite.add("03_boundary", "max_1d_strips", fmt_cases([
        (1, 20000, [(0, 0, 0), (0, 19999, 0), (0, 10000, 5000)]),
        (20000, 1, [(0, 0, 0), (19999, 0, 0), (10000, 0, 5000)]),
        (1, 20000, [(0, 9999, 10000)]),
        (20000, 1, [(9999, 0, 9999)]),
    ]))
    suite.add("03_boundary", "corners_and_radii", fmt_cases([
        (20000, 20000, [(0, 0, 0)]),
        (20000, 20000, [(19999, 19999, 0)]),
        (20000, 20000, [(0, 19999, 1), (19999, 0, 1)]),
        (20000, 20000, [(0, 0, 40000)]),
        (20000, 20000, [(0, 0, 28282)]),
        (20000, 20000, [(0, 0, 28283)]),
        (20000, 20000, [(0, 0, 28284)]),
    ]))
    suite.add("03_boundary", "vertical_vs_horizontal", fmt_cases([
        (3, 20000, [(1, 0, 1), (1, 19999, 1), (0, 10000, 2)]),
        (20000, 3, [(0, 1, 1), (19999, 1, 1), (10000, 0, 2)]),
    ]))

    suite.add("04_structured", "all_equal_and_concentric", fmt_cases([
        (1000, 1000, [(500, 500, 200)] * 100),
        (1000, 1000, [(500, 500, 10 + i * 4) for i in range(100)]),
        (1000, 1000, [(500, 500, 410 - i * 4) for i in range(100)]),
    ]))
    suite.add("04_structured", "disjoint_grid", fmt_cases([
        (1000, 1000, [(50 + (i % 10) * 100, 50 + (i // 10) * 100, 40) for i in range(100)]),
        (1000, 1000, [(50 + (i % 10) * 100, 50 + (i // 10) * 100, 50) for i in range(100)]),
        (200, 200, [(i * 2, i * 2, 1) for i in range(100)]),
    ]))
    suite.add("04_structured", "alternating_sizes", fmt_cases([
        (20000, 20000, [(i * 199, (i * 173) % 20000, 0 if i % 2 == 0 else 500) for i in range(100)]),
    ]))

    adv_nonprunable = [
        (10000 + (i % 10 - 5) * 400, 10000 + (i // 10 - 5) * 400, 7000 + (i % 7) * 50)
        for i in range(100)
    ]
    suite.add("05_adversarial", "nonprunable_100_big", fmt_cases([
        (20000, 20000, adv_nonprunable),
    ]))
    adv_crossings = [
        (10000 + (i - 50) * 2, 10000 + (i - 50) * 3, 5000 + i * 2)
        for i in range(100)
    ]
    suite.add("05_adversarial", "crossing_arcs", fmt_cases([
        (20000, 20000, adv_crossings),
    ]))
    adv_full_gaps = []
    for i in range(25):
        cy = 400 + i * 760
        adv_full_gaps.append((10000, cy, 10005))
        adv_full_gaps.append((3000, cy + 380, 150))
        adv_full_gaps.append((10000, cy + 380, 150))
        adv_full_gaps.append((17000, cy + 380, 150))
    suite.add("05_adversarial", "full_row_rebuild_stress", fmt_cases([
        (20000, 20000, adv_full_gaps),
    ]))
    adv_tangent = []
    for i in range(50):
        adv_tangent.append((10000, 10000 - i, 9000 + i))
        adv_tangent.append((10000, 10000 + i, 9000 + i))
    suite.add("05_adversarial", "tangent_ties", fmt_cases([
        (20000, 20000, adv_tangent),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=5)
    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    rng_max = random.Random(20269999)
    for case_idx in range(110):
        max_r = 25 if case_idx % 20 != 0 else 10000
        circles = [
            (rng_max.randint(10000, 19999), rng_max.randint(10000, 19999), rng_max.randint(0, max_r))
            for _ in range(100)
        ]
        max_in_cases.append((20000, 20000, circles))
    suite.add("08_max_input", "large_110_cases", fmt_cases(max_in_cases))

    max_out_cases = [(20000, 20000, [(0, 0, 0)]) for _ in range(5000)]
    suite.add("09_max_output", "many_9digit_outputs", fmt_cases(max_out_cases))

    suite.add(
        "10_format",
        "whitespace_and_layout",
        "  2\n\n  5   3\t2\n   1  1  1\n\n3 1 1  \n   12 9 2 3 3 2 7 5 4   \n",
    )

    state_cases = [
        (20000, 20000, [(10000, 10000, 40000)]),
        (20000, 20000, [(0, 0, 0)]),
        (1, 1, [(0, 0, 0)]),
        (20000, 20000, [(10000, 5000, 10000), (10000, 15000, 200)]),
        (5, 3, [(1, 1, 1), (3, 1, 1)]),
        (3, 5, [(1, 1, 1), (1, 3, 1)]),
        (20000, 20000, [(0, 0, 40000)]),
        (20000, 20000, [(19999, 19999, 1)]),
    ]
    suite.add("11_state", "mixed_state_reset", fmt_cases(state_cases))

    suite.add("12_numeric", "int32_and_isqrt_bounds", fmt_cases([
        (20000, 20000, [(10000, 10000, 40000)]),
        (20000, 20000, [(0, 0, 39999)]),
        (20000, 20000, [(10000, 10000, 9999)]),
        (20000, 20000, [(10000, 10000, 10000)]),
        (20000, 20000, [(10000, 10000, 10001)]),
        (20000, 20000, [(0, 0, 0)]),
        (20000, 20000, [(10000, 10000, 14142)]),
        (20000, 20000, [(10000, 10000, 14143)]),
    ]))

    long_run_cases = []
    for k in range(10):
        circles = [
            (2000 + (i % 10) * 1600, 2000 + (i // 10) * 1600, 4000 + ((i + k * 7) % 13) * 100)
            for i in range(100)
        ]
        long_run_cases.append((20000, 20000, circles))
    suite.add("13_long_run", "repeated_heavy_100", fmt_cases(long_run_cases))

    suite.add("14_extreme", "max_all_r40000", fmt_cases([
        (20000, 20000, [(i * 200, (i * 197) % 20000, 40000 - i) for i in range(100)]),
    ]))
    suite.add("14_extreme", "max_all_r9999_nofull", fmt_cases([
        (20000, 20000, [(1000 + i * 180, 1000 + (i * 173) % 18000, 9999 - (i % 10)) for i in range(100)]),
    ]))

    envelope_raw = (
        "02\r\n"
        "005\t003\t002  \r\n"
        "001 001 001\r\n"
        "003\t001\t001   \r\n"
        "  012  009  002\r\n"
        "03 03 02\r\n"
        "07 05 04"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eol", envelope_raw, raw=True)

    suite.skip(
        "16_recursion",
        "CIRCSCR is a flat grid of circles with no tree, graph, or recursive structure.",
    )

    suite.add("17_memory", "max_grid_400m_pixels", fmt_cases([
        (20000, 20000, [(1000 + (i % 10) * 1800, 1000 + (i // 10) * 1800, 900) for i in range(100)]),
    ]))

    suite.add("18_precision", "pythagorean_and_large_sqrt", fmt_cases([
        (20000, 20000, [(10000, 10000, 15000), (5000, 5000, 13000)]),
        (20000, 20000, [(10000, 10000, 25000), (15000, 15000, 24000)]),
        (20000, 20000, [(1000, 1000, 39997), (19000, 19000, 39998)]),
        (20000, 20000, [(10000, 10000, 39999)]),
        (10000, 10000, [(5000, 5000, 5000), (4999, 5000, 4999), (5001, 5000, 5001)]),
    ]))

    suite.skip(
        "19_collision",
        "CIRCSCR uses dense coordinate geometry with at most 100 circles and no hash keys.",
    )

    suite.add("20_heuristic_trap", "overlap_and_truncation", fmt_cases([
        (10, 10, [(0, 0, 5), (9, 9, 5), (0, 9, 5), (9, 0, 5), (5, 5, 4)]),
        (100, 100, [(50, 50, 50), (0, 0, 50), (99, 0, 50), (0, 99, 50), (99, 99, 50)]),
        (11, 11, [(5, 5, 5), (5, 5, 4), (0, 5, 1), (10, 5, 1)]),
        (7, 7, [(3, 3, 3), (2, 2, 2), (4, 4, 2)]),
    ]))

    report = suite.write()
    print(
        f"CIRCSCR suite level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
