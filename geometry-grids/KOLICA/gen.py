#!/usr/bin/env python3
from collections import defaultdict
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 500
MAX_COORD = 100000000
DIRS = ("gore", "dolje", "lijevo", "desno")
DELTA = {
    "gore": (0, 1),
    "dolje": (0, -1),
    "lijevo": (-1, 0),
    "desno": (1, 0),
}
MAX_INPUT_BYTES = 4 + MAX_N * (9 + 1 + 9 + 1 + 6 + 1)
MAX_OUTPUT_BYTES = sum(len(f"{i}\n") for i in range(1, MAX_N + 1))


def fmt(carts):
    lines = [str(len(carts))]
    for x, y, d in carts:
        lines.append(f"{x} {y} {d}")
    return "\n".join(lines) + "\n"


def parse_carts(text):
    tokens = text.split()
    n = int(tokens[0])
    assert 2 <= n <= MAX_N
    assert len(tokens) == 1 + 3 * n
    carts = []
    seen = set()
    idx = 1
    for _ in range(n):
        x = int(tokens[idx])
        y = int(tokens[idx + 1])
        d = tokens[idx + 2]
        assert 0 <= x <= MAX_COORD
        assert 0 <= y <= MAX_COORD
        assert d in DELTA
        assert (x, y) not in seen
        seen.add((x, y))
        idx += 3
        carts.append((x, y, d))
    return carts


def oracle(text):
    carts = parse_carts(text)
    n = len(carts)
    events = defaultdict(lambda: defaultdict(set))
    for i in range(n):
        xi, yi, di = carts[i]
        dxi, dyi = DELTA[di]
        for j in range(i + 1, n):
            xj, yj, dj = carts[j]
            dxj, dyj = DELTA[dj]
            ddx = dxi - dxj
            ddy = dyi - dyj
            t2 = None
            if ddx != 0:
                num = 2 * (xj - xi)
                if num % ddx == 0:
                    cand = num // ddx
                    if cand > 0 and 2 * yi + dyi * cand == 2 * yj + dyj * cand:
                        t2 = cand
            elif ddy != 0:
                num = 2 * (yj - yi)
                if num % ddy == 0:
                    cand = num // ddy
                    if cand > 0 and 2 * xi + dxi * cand == 2 * xj + dxj * cand:
                        t2 = cand
            if t2 is not None:
                px2 = 2 * xi + dxi * t2
                py2 = 2 * yi + dyi * t2
                events[t2][(px2, py2)].add(i)
                events[t2][(px2, py2)].add(j)
    alive = [True] * n
    for t2 in sorted(events):
        groups = events[t2]
        to_kill = []
        for group in groups.values():
            active = [idx for idx in group if alive[idx]]
            if len(active) >= 2:
                to_kill.extend(active)
        for idx in to_kill:
            alive[idx] = False
    survivors = [str(i + 1) for i in range(n) if alive[i]]
    if not survivors:
        return "nema\n"
    return "\n".join(survivors) + "\n"


def make_distinct_carts(rng, n, lo, hi, dirs=DIRS):
    used = set()
    carts = []
    while len(carts) < n:
        x = rng.randint(lo, hi)
        y = rng.randint(lo, hi)
        if (x, y) in used:
            continue
        used.add((x, y))
        carts.append((x, y, rng.choice(dirs)))
    return carts


def make_line_collision(n, y, start_left, start_right, step=1):
    half = n // 2
    carts = []
    for i in range(half):
        carts.append((start_left + i * step, y, "desno"))
    for i in range(n - half):
        carts.append((start_right + i * step, y, "lijevo"))
    return carts


def make_diag_collision(n, base_x, base_y, step=1):
    half = n // 2
    carts = []
    for i in range(half):
        carts.append((base_x + i * step, base_y - i * step, "desno"))
    for i in range(half, n):
        carts.append((base_x + i * step, base_y - i * step, "gore"))
    return carts


def make_cascade_chain(n):
    carts = []
    x = 1000
    y = 1000
    carts.append((x, y, "desno"))
    t = 1
    for i in range(1, n):
        carts.append((x + t, y + t, "dolje"))
        t += 2
    return carts


def make_shield_cascade(n):
    carts = []
    base_x = 10000000
    base_y = 10000000
    carts.append((base_x, base_y, "gore"))
    step = 3
    for k in range(1, n):
        tx = base_x + k * step
        ty = base_y + k * step
        if k % 2 == 1:
            carts.append((tx, ty + 1, "dolje"))
        else:
            carts.append((tx - 1, ty, "desno"))
    return carts


def make_domino_shield(n):
    carts = []
    for i in range(n):
        if i % 2 == 0:
            x = i * 2 + 10
            y = 10000000 - i * 2
            carts.append((x, y, "desno"))
        else:
            x = (i - 1) * 2 + 11
            y = 10000000 - (i - 1) * 2 - 1
            carts.append((x, y, "gore"))
    return carts


def make_random_grid(rng, _per_seed):
    choice = rng.randrange(4)
    if choice == 0:
        span = rng.randint(8, 25)
        n = rng.randint(5, min(60, (span + 1) * (span + 1)))
        return fmt(make_distinct_carts(rng, n, 0, span))
    if choice == 1:
        span = rng.randint(12, 40)
        n = rng.randint(10, min(120, (span + 1) * (span + 1)))
        return fmt(make_distinct_carts(rng, n, MAX_COORD - span, MAX_COORD))
    if choice == 2:
        n = rng.randint(20, 150)
        ys = rng.sample(range(0, 50), 5)
        used = set()
        carts = []
        while len(carts) < n:
            if rng.randrange(2) == 0:
                p = (rng.randint(0, 60), rng.choice(ys))
            else:
                p = (rng.choice(ys), rng.randint(0, 60))
            if p in used:
                continue
            used.add(p)
            carts.append((p[0], p[1], rng.choice(DIRS)))
        return fmt(carts)
    n = rng.randint(40, 200)
    base = rng.randint(100, 10000)
    diag = rng.randint(base + 30, base + 200)
    used = set()
    carts = []
    while len(carts) < n:
        offset = rng.randint(0, 120)
        if rng.randrange(3) == 0:
            p = (base + offset, diag - offset)
        else:
            p = (rng.randint(base, base + 120), rng.randint(diag - 120, diag))
        if p in used:
            continue
        used.add(p)
        carts.append((p[0], p[1], rng.choice(DIRS)))
    return fmt(carts)


def run_self_checks():
    s1 = "4\n5 5 dolje\n5 6 lijevo\n5 7 desno\n5 8 gore\n"
    assert oracle(s1) == "1\n2\n3\n4\n"
    s2 = "5\n3 3 dolje\n1 1 desno\n5 1 lijevo\n100000 500000 desno\n900000 500000 lijevo\n"
    assert oracle(s2) == "nema\n"
    s3 = "3\n10 0 gore\n0 10 desno\n15 5 lijevo\n"
    assert oracle(s3) == "2\n"
    four_way = "4\n5 0 gore\n5 10 dolje\n0 5 desno\n10 5 lijevo\n"
    assert oracle(four_way) == "nema\n"


def build():
    run_self_checks()
    suite = Suite(
        "KOLICA",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample1 = "4\n5 5 dolje\n5 6 lijevo\n5 7 desno\n5 8 gore\n"
    sample2 = "5\n3 3 dolje\n1 1 desno\n5 1 lijevo\n100000 500000 desno\n900000 500000 lijevo\n"
    sample3 = "3\n10 0 gore\n0 10 desno\n15 5 lijevo\n"
    suite.sample(sample1)
    suite.add("01_sample", "s2", sample2)
    suite.add("01_sample", "s3", sample3)

    suite.add("02_tiny", "two_apart", fmt([(0, 0, "lijevo"), (1, 0, "desno")]))
    suite.add("02_tiny", "two_headon_half", fmt([(0, 0, "desno"), (1, 0, "lijevo")]))
    suite.add("02_tiny", "two_headon_int", fmt([(0, 0, "desno"), (2, 0, "lijevo")]))
    suite.add("02_tiny", "two_vert_half", fmt([(0, 0, "gore"), (0, 1, "dolje")]))
    suite.add("02_tiny", "two_same_dir", fmt([(0, 0, "gore"), (0, 5, "gore")]))

    suite.add("03_boundary", "corners_in", fmt([
        (0, 0, "desno"),
        (MAX_COORD, 0, "lijevo"),
        (0, MAX_COORD, "dolje"),
        (MAX_COORD, MAX_COORD, "gore"),
    ]))
    suite.add("03_boundary", "max_perp_2t", fmt([
        (0, MAX_COORD, "desno"),
        (MAX_COORD, 0, "gore"),
    ]))
    suite.add("03_boundary", "max_opp_2t", fmt([
        (0, 0, "gore"),
        (0, MAX_COORD, "dolje"),
    ]))
    suite.add("03_boundary", "off_by_one_miss", fmt([
        (0, 0, "desno"),
        (1, 0, "gore"),
        (1, 1, "lijevo"),
        (0, 1, "dolje"),
    ]))
    suite.add("03_boundary", "max_edges_all_survive", fmt([
        (0, 0, "lijevo"),
        (0, MAX_COORD, "gore"),
        (MAX_COORD, 0, "dolje"),
        (MAX_COORD, MAX_COORD, "desno"),
    ]))

    suite.add("04_structured", "all_same_left", fmt([(100 + i, 500, "lijevo") for i in range(60)]))
    suite.add("04_structured", "all_same_right", fmt([(100 + i, 500, "desno") for i in range(60)]))
    suite.add("04_structured", "all_same_up", fmt([(500, 100 + i, "gore") for i in range(60)]))
    suite.add("04_structured", "all_same_down", fmt([(500, 100 + i, "dolje") for i in range(60)]))
    suite.add("04_structured", "alternating_pairs", fmt([
        (10 * i + (0 if i % 2 == 0 else 1), 1000, "desno" if i % 2 == 0 else "lijevo")
        for i in range(80)
    ]))
    suite.add("04_structured", "reverse_sorted", fmt([
        (MAX_COORD - i, MAX_COORD - i, DIRS[i % 4]) for i in range(50)
    ]))

    suite.add("05_adversarial", "line_62500", fmt(make_line_collision(MAX_N, 50000000, 0, 50000000, 1)))
    suite.add("05_adversarial", "diag_62500", fmt(make_diag_collision(MAX_N, 100000, 200000, 1)))
    suite.add("05_adversarial", "cascade_500", fmt(make_cascade_chain(MAX_N)))
    suite.add("05_adversarial", "shield_500", fmt(make_shield_cascade(MAX_N)))

    suite.random_cases(make_random_grid, seeds=32, per_seed=1)

    for idx_pos, (x2, y2) in enumerate(((7, 5), (7, 7), (5, 7))):
        for d1 in range(4):
            for d2 in range(4):
                carts = [(5, 5, DIRS[d1]), (x2, y2, DIRS[d2])]
                suite.add("07_exhaustive", f"p{idx_pos}_{d1}_{d2}", fmt(carts))

    max_in_carts = [
        (MAX_COORD - i, MAX_COORD - (i // 2), "lijevo")
        for i in range(MAX_N)
    ]
    suite.add("08_max_input", "all_9digit_lijevo", fmt(max_in_carts))

    max_out_carts = [
        (MAX_COORD - i, 10000000 + i, "lijevo" if i < 250 else "desno")
        for i in range(MAX_N)
    ]
    suite.add("09_max_output", "all_500_survive", fmt(max_out_carts))

    fmt_text = "\n  5 \n\n  3\t\t3   dolje  \n 1 1 desno\n\n5   1   lijevo\n100000\t500000 desno\n900000 500000 lijevo   \n\n"
    suite.add("10_format", "blank_tabs_spaces", fmt_text, raw=True, expected="nema\n")

    state_carts = []
    for i in range(100):
        base = 100 + i * 10
        state_carts.append((base, base, "desno"))
        state_carts.append((base + 4, base, "lijevo"))
        state_carts.append((base + 2, base - 2, "gore"))
        state_carts.append((base + 2, base + 1000, "dolje"))
        state_carts.append((base + 9, base + 50000, "gore"))
    suite.add("11_state", "mixed_500", fmt(state_carts))

    suite.add("12_numeric", "extreme_times", fmt([
        (0, 100000000, "desno"),
        (100000000, 0, "gore"),
        (0, 50000000, "desno"),
        (100000000, 50000000, "lijevo"),
        (0, 99999999, "desno"),
        (99999999, 99999999, "lijevo"),
        (0, 1, "desno"),
        (1, 1, "lijevo"),
        (50000000, 100000000, "gore"),
    ]))

    long_carts = []
    for i in range(MAX_N // 2):
        gap = 1 + i * 400000
        y = i * 2 + 100
        long_carts.append((0, y, "desno"))
        long_carts.append((gap, y, "lijevo"))
    suite.add("13_long_run", "250_waves", fmt(long_carts))

    extreme_carts = []
    for i in range(250):
        extreme_carts.append((i * 400000, 100000000 - i * 400000, "desno"))
    for i in range(250):
        extreme_carts.append((i * 400000 + 100000, 100000000 - (i * 400000 + 100000), "gore"))
    suite.add("14_extreme", "max_span_diag", fmt(extreme_carts))

    env_text = (
        "005\r\n"
        "000000003\t000000003\tdolje   \r\n"
        "000001\t000001\tdesno\r\n"
        "0005\t0001\tlijevo \r\n"
        "0100000 0500000 desno\r\n"
        "0900000 0500000 lijevo"
    )
    suite.add("15_envelope", "crlf_leading_zeros_eof", env_text, raw=True, expected="nema\n")

    suite.add("16_recursion", "domino_shield_500", fmt(make_domino_shield(MAX_N)))

    mem_carts = make_line_collision(MAX_N, 99999999, 0, MAX_COORD - 250, 1)
    suite.add("17_memory", "max_events_wide_t", fmt(mem_carts))

    suite.add("18_precision", "half_vs_int_large", fmt([
        (0, 50000000, "desno"),
        (99999999, 50000000, "lijevo"),
        (50000000, 0, "gore"),
        (50000000, 100000000, "dolje"),
        (0, 10000000, "desno"),
        (10000000, 10000000, "lijevo"),
        (5000000, 5000000, "gore"),
        (5000000, 15000000, "dolje"),
        (1, 20000000, "desno"),
        (2, 20000000, "lijevo"),
    ]))

    storm_carts = []
    cx = 50000000
    cy = 50000000
    for r in range(1, 126):
        d = r * 1000
        storm_carts.append((cx - d, cy, "desno"))
        storm_carts.append((cx + d, cy, "lijevo"))
        storm_carts.append((cx, cy - d, "gore"))
        storm_carts.append((cx, cy + d, "dolje"))
    suite.add("19_collision", "concentric_4way_storm", fmt(storm_carts))

    trap_carts = [
        (0, 0, "desno"),
        (1, 0, "lijevo"),
        (2, 2, "dolje"),
        (100, 100, "desno"),
        (110, 100, "lijevo"),
        (105, 105, "dolje"),
        (200, 200, "gore"),
        (200, 204, "dolje"),
        (202, 202, "lijevo"),
        (210, 210, "desno"),
        (220, 200, "gore"),
        (225, 205, "lijevo"),
        (300, 300, "desno"),
        (301, 300, "lijevo"),
        (305, 295, "gore"),
        (305, 305, "dolje"),
    ]
    suite.add("20_heuristic_trap", "threeway_and_order", fmt(trap_carts))

    suite.write()


if __name__ == "__main__":
    build()
