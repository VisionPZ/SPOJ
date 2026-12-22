#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_DIM = 40000
MAX_PIXELS = 1000000
MAX_INPUT_BYTES = len("20\n") + 20 * len("40000 40000 40000 40000 1000000 39999 39999 100 100 100 100\n")
MAX_OUTPUT_BYTES = 9 * len("Case #1: 1599999999\n") + 11 * len("Case #10: 1599999999\n")


def generate_pixels_set(w, h, n, x0, y0, a, b, c, d):
    seen = set()
    x, y = x0, y0
    for i in range(n):
        pos = x * h + y
        if pos in seen:
            break
        seen.add(pos)
        if i + 1 < n:
            nx = (x * a + y * b + 1) % w
            y = (x * c + y * d + 1) % h
            x = nx
    return seen


def gap_free_count(indices, limit, span):
    if not indices:
        return max(0, limit - span + 1)
    indices.sort()
    good = 0
    prev = -1
    for cur in indices:
        gap = cur - prev - span
        if gap > 0:
            good += gap
        prev = cur
    gap = limit - prev - span
    if gap > 0:
        good += gap
    return good


def oracle_prefix_2d(w, h, p, q, n, x0, y0, a, b, c, d):
    seen = generate_pixels_set(w, h, n, x0, y0, a, b, c, d)
    stride = w + 1
    pref = [0] * ((h + 1) * stride)
    for pos in seen:
        x = pos // h
        y = pos - x * h
        pref[(y + 1) * stride + x + 1] = 1
    for y in range(1, h + 1):
        row = y * stride
        prev_row = row - stride
        acc = 0
        for x in range(1, w + 1):
            acc += pref[row + x]
            pref[row + x] = pref[prev_row + x] + acc
    good = 0
    max_ox = w - p
    max_oy = h - q
    for oy in range(max_oy + 1):
        r0 = oy * stride
        r1 = (oy + q) * stride
        for ox in range(max_ox + 1):
            if pref[r1 + ox + p] - pref[r0 + ox + p] - pref[r1 + ox] + pref[r0 + ox] == 0:
                good += 1
    return good


def oracle_1d_slice(limit_outer, limit_inner, span_inner, seen, swap):
    buckets = [[] for _ in range(limit_outer)]
    h = limit_outer if not swap else limit_inner
    for pos in seen:
        x = pos // h
        y = pos - x * h
        if swap:
            buckets[x].append(y)
        else:
            buckets[y].append(x)
    total = 0
    for items in buckets:
        total += gap_free_count(items, limit_inner, span_inner)
    return total


def oracle_rect_union(w, h, p, q, seen):
    valid_w = w - p + 1
    valid_h = h - q + 1
    max_ox = valid_w - 1
    max_oy = valid_h - 1
    events = []
    for pos in seen:
        x = pos // h
        y = pos - x * h
        x1 = x - p + 1
        if x1 < 0:
            x1 = 0
        x2 = x if x < max_ox else max_ox
        y1 = y - q + 1
        if y1 < 0:
            y1 = 0
        y2 = y if y < max_oy else max_oy
        events.append((y1, 1, x1, x2))
        events.append((y2 + 1, -1, x1, x2))
    events.sort()
    active = []
    covered = 0
    prev_y = 0
    i = 0
    m = len(events)
    while i < m:
        cur_y = events[i][0]
        if active and cur_y > prev_y:
            active.sort()
            cur_l, cur_r = active[0]
            width_cov = 0
            for l, r in active[1:]:
                if l <= cur_r + 1:
                    if r > cur_r:
                        cur_r = r
                else:
                    width_cov += cur_r - cur_l + 1
                    cur_l, cur_r = l, r
            width_cov += cur_r - cur_l + 1
            covered += width_cov * (cur_y - prev_y)
        while i < m and events[i][0] == cur_y:
            _, kind, x1, x2 = events[i]
            if kind == 1:
                active.append((x1, x2))
            else:
                active.remove((x1, x2))
            i += 1
        prev_y = cur_y
    return valid_w * valid_h - covered


def solve_one(w, h, p, q, n, x0, y0, a, b, c, d):
    if p == w and q == h:
        return 0
    if p == 1 and q == 1:
        if n == 1:
            return w * h - 1
        seen = generate_pixels_set(w, h, n, x0, y0, a, b, c, d)
        return w * h - len(seen)
    if w * h <= 20000:
        return oracle_prefix_2d(w, h, p, q, n, x0, y0, a, b, c, d)
    seen = generate_pixels_set(w, h, n, x0, y0, a, b, c, d)
    if q == 1:
        return oracle_1d_slice(h, w, p, seen, False)
    if p == 1:
        return oracle_1d_slice(w, h, q, seen, True)
    return oracle_rect_union(w, h, p, q, seen)


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    out = []
    pos = 1
    for tc in range(1, t + 1):
        vals = [int(tokens[pos + i]) for i in range(11)]
        pos += 11
        ans = solve_one(*vals)
        out.append(f"Case #{tc}: {ans}")
    return "\n".join(out) + "\n"


def format_cases(rows):
    return f"{len(rows)}\n" + "\n".join(" ".join(str(v) for v in row) for row in rows) + "\n"


SAMPLE = format_cases([
    (4, 4, 2, 2, 1, 0, 2, 1, 2, 3, 4),
    (4, 4, 1, 1, 3, 1, 1, 2, 2, 2, 2),
    (6, 10, 3, 2, 2, 0, 0, 5, 4, 3, 2),
    (16, 18, 5, 1, 5, 10, 8, 21, 27, 29, 87),
    (14, 15, 12, 4, 4, 3, 5, 84, 74, 53, 68),
])


def check_asserts():
    expected = "\n".join([
        "Case #1: 7",
        "Case #2: 15",
        "Case #3: 32",
        "Case #4: 197",
        "Case #5: 16",
    ]) + "\n"
    assert oracle(SAMPLE) == expected
    assert solve_one(1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1) == 0
    assert oracle_prefix_2d(16, 18, 5, 1, 5, 10, 8, 21, 27, 29, 87) == 197
    assert oracle_1d_slice(18, 16, 5, generate_pixels_set(16, 18, 5, 10, 8, 21, 27, 29, 87), False) == 197
    assert oracle_rect_union(14, 15, 12, 4, generate_pixels_set(14, 15, 4, 3, 5, 84, 74, 53, 68)) == 16


def build_suite():
    check_asserts()
    suite = Suite(
        "HC12III",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "min1x1", format_cases([
        (1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1),
    ]))
    suite.add("02_tiny", "tiny_shapes", format_cases([
        (1, 2, 1, 1, 1, 0, 0, 1, 1, 1, 1),
        (2, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1),
        (1, 2, 1, 2, 2, 0, 1, 1, 1, 1, 1),
        (2, 1, 2, 1, 2, 1, 0, 1, 1, 1, 1),
        (2, 2, 1, 1, 4, 0, 0, 1, 2, 3, 4),
        (2, 2, 2, 1, 1, 0, 0, 1, 1, 1, 1),
        (2, 2, 1, 2, 1, 1, 1, 1, 1, 1, 1),
        (2, 2, 2, 2, 1, 0, 1, 1, 1, 1, 1),
        (3, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1),
        (3, 3, 2, 2, 1, 0, 0, 1, 1, 1, 1),
        (3, 3, 2, 2, 1, 2, 2, 1, 1, 1, 1),
        (3, 3, 2, 2, 1, 0, 2, 1, 1, 1, 1),
        (3, 3, 2, 2, 1, 2, 0, 1, 1, 1, 1),
    ]))

    suite.add("03_boundary", "word_edges", format_cases([
        (65, 5, 1, 1, 1, 63, 0, 1, 1, 1, 1),
        (65, 5, 1, 1, 1, 64, 0, 1, 1, 1, 1),
        (129, 4, 2, 2, 2, 63, 1, 1, 1, 1, 1),
        (4097, 3, 1, 1, 1, 4095, 0, 1, 1, 1, 1),
        (4097, 3, 1, 1, 1, 4096, 0, 1, 1, 1, 1),
        (40000, 1, 1, 1, 1, 39999, 0, 1, 1, 1, 1),
        (1, 40000, 1, 1, 1, 0, 39999, 1, 1, 1, 1),
        (40000, 1, 40000, 1, 1, 0, 0, 1, 1, 1, 1),
        (1, 40000, 1, 40000, 1, 0, 0, 1, 1, 1, 1),
        (40000, 1, 20000, 1, 1000, 0, 0, 100, 100, 100, 100),
        (1, 40000, 1, 20000, 1000, 0, 0, 100, 100, 100, 100),
        (40000, 40000, 40000, 1, 500, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 1, 40000, 500, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 40000, 40000, 1, 39999, 39999, 100, 100, 100, 100),
    ]))
    suite.add("03_boundary", "bitset_levels", format_cases([
        (4100, 4, 1, 1, 40, 0, 0, 1, 2, 1, 1),
        (4100, 4, 10, 1, 40, 63, 0, 64, 1, 1, 1),
        (4100, 4, 1, 3, 40, 64, 0, 63, 1, 1, 1),
        (8200, 5, 1, 1, 25, 4095, 2, 1, 1, 1, 1),
        (8200, 5, 1, 4, 25, 4096, 1, 1, 1, 1, 1),
        (40000, 3, 1, 1, 20, 0, 0, 99, 1, 1, 1),
        (40000, 3, 2, 1, 20, 39999, 2, 1, 100, 100, 1),
        (40000, 3, 39999, 1, 20, 0, 0, 100, 99, 98, 97),
        (3, 40000, 1, 39999, 20, 0, 0, 100, 99, 98, 97),
    ]))

    suite.add("04_structured", "patterns", format_cases([
        (50, 50, 5, 5, 2500, 0, 0, 1, 1, 1, 1),
        (50, 50, 1, 1, 2500, 1, 1, 2, 2, 2, 2),
        (60, 40, 10, 8, 500, 0, 0, 1, 2, 2, 1),
        (64, 64, 8, 8, 4096, 0, 0, 4, 4, 4, 4),
        (64, 64, 1, 64, 100, 5, 5, 1, 4, 1, 4),
        (64, 64, 64, 1, 100, 5, 5, 4, 1, 4, 1),
        (97, 89, 7, 11, 200, 0, 0, 97, 89, 83, 79),
        (100, 100, 1, 1, 10000, 0, 0, 100, 100, 100, 100),
        (100, 100, 50, 50, 10000, 0, 0, 100, 100, 100, 100),
        (128, 128, 16, 16, 1000, 63, 63, 64, 64, 64, 64),
    ]))
    suite.add("04_structured", "all_same_and_cycle", format_cases([
        (100, 100, 10, 10, 10000, 99, 99, 1, 1, 1, 1),
        (100, 100, 10, 10, 10000, 1, 1, 100, 100, 100, 100),
        (101, 101, 1, 1, 10201, 50, 50, 100, 1, 1, 100),
        (101, 101, 2, 2, 10201, 50, 50, 100, 1, 1, 100),
        (101, 101, 101, 1, 10201, 50, 50, 100, 1, 1, 100),
        (101, 101, 1, 101, 10201, 50, 50, 100, 1, 1, 100),
    ]))

    suite.add("05_adversarial", "heavy_dups_and_churn", format_cases([
        (40000, 40000, 1, 1, 1000000, 0, 0, 1, 1, 1, 1),
        (40000, 40000, 100, 100, 1000000, 0, 0, 1, 1, 1, 1),
        (40000, 40000, 20000, 20000, 1000000, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 1, 1, 1000000, 19999, 19999, 100, 100, 100, 100),
        (40000, 40000, 17, 1, 1000000, 0, 0, 97, 89, 83, 79),
        (40000, 40000, 1, 17, 1000000, 0, 0, 97, 89, 83, 79),
        (39989, 39983, 251, 1, 1000000, 7, 13, 97, 91, 89, 83),
        (39989, 39983, 1, 251, 1000000, 13, 7, 83, 89, 91, 97),
    ]))
    suite.add("05_adversarial", "sparse_word_jumps", format_cases([
        (40000, 100, 100, 1, 1000000, 0, 0, 100, 1, 1, 1),
        (40000, 100, 1, 1, 1000000, 63, 0, 99, 2, 1, 3),
        (40000, 100, 500, 1, 1000000, 4095, 0, 100, 3, 2, 1),
        (40000, 100, 39999, 1, 1000000, 0, 0, 97, 1, 1, 97),
        (40000, 200, 1, 20, 1000000, 0, 0, 97, 1, 1, 97),
    ]))

    def make_random(rng, per_seed):
        rows = []
        case_n = rng.randint(10, 20)
        for _ in range(case_n):
            mode = rng.randint(0, 4)
            if mode == 0:
                w = rng.randint(1, 35)
                h = rng.randint(1, 35)
                p = rng.randint(1, w)
                q = rng.randint(1, h)
                n = rng.randint(1, min(per_seed, w * h))
            elif mode == 1:
                w = rng.randint(1, 140)
                h = rng.randint(1, 140)
                p = rng.randint(1, w)
                q = rng.randint(1, h)
                n = rng.randint(1, min(300, w * h))
            elif mode == 2:
                w = rng.randint(1, 40000)
                h = rng.randint(1, 40000)
                p = rng.randint(1, w)
                q = 1
                n = rng.randint(1, min(1500, w * h))
            elif mode == 3:
                w = rng.randint(1, 40000)
                h = rng.randint(1, 40000)
                p = 1
                q = rng.randint(1, h)
                n = rng.randint(1, min(1500, w * h))
            else:
                w = rng.randint(1, 40000)
                h = rng.randint(1, 40000)
                p = 1
                q = 1
                n = rng.randint(1, min(1500, w * h))
            x0 = rng.randint(0, w - 1)
            y0 = rng.randint(0, h - 1)
            a = rng.randint(1, 100)
            b = rng.randint(1, 100)
            c = rng.randint(1, 100)
            d = rng.randint(1, 100)
            rows.append((w, h, p, q, n, x0, y0, a, b, c, d))
        return format_cases(rows)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for w in range(1, 4):
            for h in range(1, 4):
                rows = []
                for p in range(1, w + 1):
                    for q in range(1, h + 1):
                        rows.append((w, h, p, q, 1, 0, 0, 2, 2, 2, 2))
                        if w * h >= 2 and len(rows) < 20:
                            rows.append((w, h, p, q, min(w * h, 4), w - 1, h - 1, 2, 3, 5, 7))
                items.append((f"w{w}h{h}", format_cases(rows[:20])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_all_digits", format_cases([
        (40000, 40000, 40000, 40000, 1000000, 39999, 39999, 100, 100, 100, 100)
        for _ in range(20)
    ]))

    suite.add("09_max_output", "max_20_full_answers", format_cases([
        (40000, 40000, 1, 1, 1, i, i, 100, 100, 100, 100)
        for i in range(20)
    ]))

    suite.add(
        "10_format",
        "spaces_and_blanks",
        "  3  \n\n  4   4   2   2   1   0   2   1   2   3   4   \n\n"
        "4 4 1 1 3 1 1 2 2 2 2\n"
        "   6  10  3  2  2  0  0  5  4  3  2  \n\n",
    )
    suite.add(
        "10_format",
        "crlf_and_blanks",
        "2\r\n\r\n16 18 5 1 5 10 8 21 27 29 87\r\n\r\n14 15 12 4 4 3 5 84 74 53 68\r\n",
        expected=oracle("2\n16 18 5 1 5 10 8 21 27 29 87\n14 15 12 4 4 3 5 84 74 53 68\n"),
        raw=True,
    )

    suite.add("11_state", "big_then_tiny", format_cases([
        (40000, 40000, 1, 1, 1000000, 0, 0, 97, 89, 83, 79),
        (2, 2, 1, 1, 1, 0, 0, 1, 1, 1, 1),
        (40000, 40000, 40000, 1, 1000000, 39999, 39999, 91, 93, 95, 97),
        (3, 3, 2, 2, 1, 1, 1, 1, 1, 1, 1),
        (40000, 40000, 1, 40000, 1000000, 1234, 5678, 71, 73, 79, 83),
        (4, 4, 2, 2, 1, 0, 2, 1, 2, 3, 4),
        (40000, 40000, 40000, 40000, 1, 0, 0, 100, 100, 100, 100),
        (4, 4, 1, 1, 3, 1, 1, 2, 2, 2, 2),
        (40000, 40000, 17, 1, 1000000, 1, 2, 100, 99, 98, 97),
        (1, 1, 1, 1, 1, 0, 0, 1, 1, 1, 1),
    ]))
    suite.add("11_state", "repeated_identical", format_cases([
        (16, 18, 5, 1, 5, 10, 8, 21, 27, 29, 87)
        for _ in range(20)
    ]))

    suite.add("12_numeric", "max_products_and_counts", format_cases([
        (40000, 40000, 1, 1, 1, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 1, 1, 2, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 1, 1, 1000000, 39999, 39999, 100, 100, 100, 100),
        (1000, 1000, 1, 1, 1000000, 999, 999, 100, 100, 100, 100),
        (1000, 1000, 2, 2, 1000000, 999, 999, 100, 100, 100, 100),
        (31623, 31623, 1, 1, 1, 31622, 31622, 100, 100, 100, 100),
        (31622, 31623, 1, 1, 1, 0, 0, 1, 1, 1, 1),
        (40000, 25000, 1, 1, 1, 0, 0, 1, 1, 1, 1),
        (25000, 40000, 1, 1, 1, 0, 0, 1, 1, 1, 1),
        (40000, 40000, 1, 2, 1, 0, 0, 1, 1, 1, 1),
        (40000, 40000, 2, 1, 1, 0, 0, 1, 1, 1, 1),
    ]))

    suite.add("13_long_run", "twenty_max_q1_churn", format_cases([
        (39999, 39997, (i * 13 + 1), 1, 1000000, (i * 19 + 7) % 39999, (i * 29 + 11) % 39997,
         97 if i % 4 == 0 else (1 if i % 4 == 1 else (2 if i % 4 == 2 else 3)),
         89 if i % 4 == 0 else (2 if i % 4 == 1 else (3 if i % 4 == 2 else 5)),
         83 if i % 4 == 0 else (3 if i % 4 == 1 else (5 if i % 4 == 2 else 7)),
         79 if i % 4 == 0 else (4 if i % 4 == 1 else (7 if i % 4 == 2 else 11)))
        for i in range(20)
    ]))

    suite.add("14_extreme", "combined_maxima", format_cases([
        (40000, 40000, 1, 1, 1000000, 39999, 39999, 97, 89, 83, 79),
        (40000, 40000, 1, 1, 1000000, 0, 0, 100, 99, 98, 97),
        (40000, 40000, 40000, 1, 1000000, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 1, 40000, 1000000, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 40000, 40000, 1000000, 39999, 39999, 100, 100, 100, 100),
        (40000, 40000, 100, 1, 1000000, 12345, 23456, 71, 73, 79, 83),
        (40000, 40000, 1, 100, 1000000, 23456, 12345, 83, 79, 73, 71),
        (40000, 40000, 20000, 1, 1000000, 39999, 0, 53, 59, 61, 67),
        (40000, 40000, 1, 20000, 1000000, 0, 39999, 67, 61, 59, 53),
        (40000, 40000, 39999, 1, 1000000, 39998, 39999, 97, 97, 97, 97),
        (40000, 40000, 1, 39999, 1000000, 39999, 39998, 97, 97, 97, 97),
        (39989, 39983, 1, 1, 1000000, 39988, 39982, 100, 97, 89, 83),
        (39989, 39983, 17, 1, 1000000, 1, 2, 83, 89, 97, 100),
        (39989, 39983, 1, 17, 1000000, 2, 1, 79, 83, 89, 97),
        (40000, 40000, 2, 1, 1000000, 39999, 39999, 100, 100, 99, 98),
        (40000, 40000, 1, 2, 1000000, 39999, 39999, 98, 99, 100, 100),
        (40000, 40000, 500, 1, 1000000, 63, 64, 64, 63, 65, 66),
        (40000, 40000, 1, 500, 1000000, 64, 63, 66, 65, 63, 64),
        (40000, 40000, 4096, 1, 1000000, 4095, 4096, 100, 1, 1, 100),
        (40000, 40000, 1, 4096, 1000000, 4096, 4095, 1, 100, 100, 1),
    ]))

    env_clean = (
        "3\n"
        "4 4 2 2 1 0 2 1 2 3 4\n"
        "4 4 1 1 3 1 1 2 2 2 2\n"
        "6 10 3 2 2 0 0 5 4 3 2\n"
    )
    suite.add(
        "15_envelope",
        "no_eof_newline_zeros_tabs_crlf",
        "0003\t\r\n   \r\n"
        "0004\t0004 0002\t0002 0001 0000 0002 0001 0002 0003 0004   \r\n"
        "\t  \t\r\n"
        "004 004 001 001 003 001 001 002 002 002 002\t\r\n"
        "00006 00010 0003 0002 0002 0000 0000 0005 0004 0003 0002",
        expected=oracle(env_clean),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "single_no_newline",
        "1 1 1 1 1 1 0 0 1 1 1 1",
        expected="Case #1: 0\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "problem computes grid placements iteratively from a fixed recurrence with no graph, tree, or recursive definition",
    )

    suite.add("17_memory", "full_static_arrays", format_cases([
        (40000, 40000, 1, 1, 1000000, 39999, 39999, 97, 89, 83, 79),
        (40000, 40000, 100, 1, 1000000, 0, 0, 89, 97, 79, 83),
    ]))

    suite.skip(
        "18_precision",
        "all coordinates, recurrence steps, and placement counts are exact integers with no floating-point arithmetic or rounding",
    )

    suite.add("19_collision", "coordinate_and_word_collisions", format_cases([
        (64, 64, 4, 4, 4096, 0, 0, 1, 1, 1, 1),
        (64, 64, 1, 1, 4096, 0, 0, 64, 64, 64, 64),
        (40000, 40000, 1, 1, 1000000, 0, 0, 100, 100, 100, 100),
        (40000, 40000, 100, 1, 1000000, 63, 0, 64, 64, 64, 64),
        (40000, 40000, 1, 100, 1000000, 0, 63, 64, 64, 64, 64),
        (40000, 40000, 64, 1, 1000000, 63, 63, 1, 1, 1, 1),
        (40000, 40000, 1, 64, 1000000, 4095, 4095, 1, 1, 1, 1),
        (100, 100, 5, 5, 10000, 0, 0, 10, 20, 30, 40),
    ]))

    suite.skip(
        "20_heuristic_trap",
        "exact counting over all valid placements allows no greedy choice, approximation, or heuristic decision",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
