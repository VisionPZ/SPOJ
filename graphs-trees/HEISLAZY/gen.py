#!/usr/bin/env python3
from collections import deque
from decimal import Decimal, ROUND_HALF_UP, getcontext
import math
from pathlib import Path
import random
import sys

getcontext().prec = 60

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SENTINEL = "-1 -1 -1 -1 -1"
MAX_INPUT_BYTES = 500000
MAX_OUTPUT_BYTES = 50000

SAMPLE_TEXT = """1 10 10 20 10
11 10 9
1 20 10 10 10
11 10 9
2 1 1 12 1
3 1 6
8 1 5
1 12 12 1 1
6 6 9
5 10 10 1 1
3 3 7
8 3 7
8 8 7
3 8 7
5 5 5
-1 -1 -1 -1 -1
"""


def parse_cases(text):
    tokens = text.split()
    pos = 0
    cases = []
    while pos < len(tokens):
        cat_count = int(tokens[pos])
        if cat_count < 0:
            break
        px = int(tokens[pos + 1])
        py = int(tokens[pos + 2])
        lx = int(tokens[pos + 3])
        ly = int(tokens[pos + 4])
        pos += 5
        cats = []
        for _ in range(cat_count):
            cx = int(tokens[pos])
            cy = int(tokens[pos + 1])
            strength = int(tokens[pos + 2])
            pos += 3
            cats.append((cx, cy, strength))
        cases.append((px, py, lx, ly, cats))
    return cases


def spfa_decimal_solve(px, py, lx, ly, cats):
    nodes = [(px, py, 0)] + cats + [(lx, ly, 0)]
    node_count = len(nodes)
    target = node_count - 1
    inf = Decimal("1e40")
    dist = [inf] * node_count
    in_queue = [False] * node_count
    dist[0] = Decimal(0)
    queue = deque([0])
    in_queue[0] = True
    while queue:
        cur = queue.popleft()
        in_queue[cur] = False
        cur_x, cur_y, cur_f = nodes[cur]
        cur_d = dist[cur]
        if cur_d >= dist[target] and cur != 0:
            continue
        for nxt in range(1, node_count):
            if nxt == cur:
                continue
            nx, ny, _ = nodes[nxt]
            dx = cur_x - nx
            dy = cur_y - ny
            d_val = Decimal(dx * dx + dy * dy).sqrt()
            if cur_f > 0:
                jump = abs(d_val - Decimal(cur_f))
                w = jump if jump < d_val else d_val
            else:
                w = d_val
            cand = cur_d + w
            if cand < dist[nxt]:
                dist[nxt] = cand
                if nxt != target and not in_queue[nxt]:
                    queue.append(nxt)
                    in_queue[nxt] = True
    return dist[target]


def spfa_fast_solve(px, py, lx, ly, cats):
    nodes = [(px, py, 0)] + cats + [(lx, ly, 0)]
    node_count = len(nodes)
    target = node_count - 1
    dist = [math.inf] * node_count
    parent = [-1] * node_count
    in_queue = [False] * node_count
    dist[0] = 0.0
    queue = deque([0])
    in_queue[0] = True
    sqrt = math.sqrt
    while queue:
        cur = queue.popleft()
        in_queue[cur] = False
        cur_x, cur_y, cur_f = nodes[cur]
        cur_d = dist[cur]
        if cur != 0 and cur_d >= dist[target]:
            continue
        cur_f_sq = cur_f * cur_f
        for nxt in range(1, node_count):
            if nxt == cur:
                continue
            nx, ny, _ = nodes[nxt]
            dx = cur_x - nx
            dy = cur_y - ny
            d_sq = dx * dx + dy * dy
            d_val = sqrt(d_sq)
            if cur_f > 0:
                diff_sq = d_sq - cur_f_sq if d_sq >= cur_f_sq else cur_f_sq - d_sq
                jump = diff_sq / (d_val + cur_f)
                w = jump if jump < d_val else d_val
            else:
                w = d_val
            cand = cur_d + w
            if cand < dist[nxt]:
                dist[nxt] = cand
                parent[nxt] = cur
                if nxt != target and not in_queue[nxt]:
                    queue.append(nxt)
                    in_queue[nxt] = True
    exact = Decimal(0)
    node = target
    while node != 0 and node != -1:
        prev = parent[node]
        px1, py1, pf1 = nodes[prev]
        px2, py2, _ = nodes[node]
        d_val = Decimal((px1 - px2) ** 2 + (py1 - py2) ** 2).sqrt()
        if pf1 > 0:
            jump = abs(d_val - Decimal(pf1))
            exact += jump if jump < d_val else d_val
        else:
            exact += d_val
        node = prev
    return exact


def format_decimal(val):
    rounded = val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return format(rounded, "f")


def oracle(text):
    lines = []
    for px, py, lx, ly, cats in parse_cases(text):
        if len(cats) <= 12:
            ans = spfa_decimal_solve(px, py, lx, ly, cats)
        else:
            ans = spfa_fast_solve(px, py, lx, ly, cats)
        lines.append(format_decimal(ans))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(px, py, lx, ly, cats):
    rows = [f"{len(cats)} {px} {py} {lx} {ly}"]
    for cx, cy, f_val in cats:
        rows.append(f"{cx} {cy} {f_val}")
    return "\n".join(rows)


def pack(cases):
    return "\n".join(cases) + "\n" + SENTINEL


def unique_points(rng, count, low, high):
    used = set()
    pts = []
    while len(pts) < count:
        pt = (rng.randint(low, high), rng.randint(low, high))
        if pt not in used:
            used.add(pt)
            pts.append(pt)
    return pts


def random_case(rng, min_n, max_n, low, high, f_low, f_high):
    n_val = rng.randint(min_n, max_n)
    pts = unique_points(rng, n_val + 2, low, high)
    px, py = pts[0]
    lx, ly = pts[1]
    cats = [(pts[i + 2][0], pts[i + 2][1], rng.randint(f_low, f_high))
            for i in range(n_val)]
    return format_case(px, py, lx, ly, cats)


def make_chain_case(count, step, overshoot, base_x=1, base_y=1):
    px, py = base_x, base_y
    cats = []
    for i in range(count):
        cx = base_x + (i + 1) * step
        cy = base_y
        cats.append((cx, cy, step + overshoot))
    lx = base_x + (count + 1) * step
    ly = base_y
    return format_case(px, py, lx, ly, cats)


def make_zigzag_max_case(seed, use_big_coords=True):
    rng = random.Random(seed)
    count = 100
    if use_big_coords:
        base_x = 1
        base_y = 1
        step_x = 9000000
        step_y = 4000000
        cats = []
        cur_x, cur_y = base_x, base_y
        for i in range(count):
            cur_x += step_x + rng.randint(0, 100000)
            cur_y = base_y + (step_y if i % 2 == 0 else 0) + rng.randint(0, 100000)
            f_val = 9500000 + rng.randint(-500000, 1000000)
            cats.append((cur_x, cur_y, f_val))
        lx = cur_x + step_x
        ly = base_y + step_y
        return format_case(base_x, base_y, lx, ly, cats)
    return random_case(rng, 100, 100, 1, 1000000000, 1, 1000000000)


def make_full_relax_case(count):
    px, py = 1, 1
    cats = []
    cur_x, cur_y = 1, 1
    for i in range(count):
        nxt_x = cur_x + 1000000
        nxt_y = cur_y + 1000000
        f_val = 1414214 - i * 10
        cats.append((nxt_x, nxt_y, f_val))
        cur_x, cur_y = nxt_x, nxt_y
    return format_case(px, py, cur_x + 1000000, cur_y + 1000000, cats)


def build_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        mode = idx % 4
        if mode == 0:
            cases.append(random_case(rng, 1, 8, 1, 30, 1, 40))
        elif mode == 1:
            cases.append(random_case(rng, 1, 6, 1, 1000, 1, 1500))
        elif mode == 2:
            cases.append(random_case(rng, 1, 5, 1, 1000000000, 1, 1000000000))
        else:
            cases.append(random_case(rng, 1, 10, 1, 100, 1, 50))
    return pack(cases)


def build_exhaustive():
    out = []
    cases_a = []
    for cx in range(1, 5):
        for f_val in range(1, 7):
            cases_a.append(format_case(1, 1, 5, 1, [(cx + 1, 1, f_val)]))
    out.append(("n1_collinear_f", pack(cases_a)))
    cases_b = []
    for cy in range(1, 5):
        for f_val in range(1, 7):
            cases_b.append(format_case(1, 1, 5, 1, [(3, cy + 1, f_val)]))
    out.append(("n1_offaxis_f", pack(cases_b)))
    cases_c = []
    for c1x in (2, 3, 4):
        for c2x in (3, 4, 5):
            if c2x == c1x:
                continue
            for f1 in (1, 2, 4):
                for f2 in (1, 2, 4):
                    cases_c.append(format_case(1, 1, 6, 1, [(c1x, 1, f1), (c2x, 1, f2)]))
    out.append(("n2_collinear", pack(cases_c)))
    cases_d = []
    for f1 in range(1, 6):
        for f2 in range(1, 6):
            cases_d.append(format_case(1, 1, 4, 4, [(2, 3, f1), (3, 2, f2)]))
    out.append(("n2_symmetric", pack(cases_d)))
    return out


def verify_oracle_asserts():
    assert format_decimal(spfa_decimal_solve(10, 10, 20, 10, [(11, 10, 9)])) == "1.00"
    assert format_decimal(spfa_decimal_solve(20, 10, 10, 10, [(11, 10, 9)])) == "10.00"
    assert format_decimal(spfa_decimal_solve(1, 1, 12, 1, [(3, 1, 6), (8, 1, 5)])) == "4.00"
    assert format_decimal(spfa_decimal_solve(12, 12, 1, 1, [(6, 6, 9)])) == "10.41"
    assert format_decimal(
        spfa_decimal_solve(10, 10, 1, 1, [(3, 3, 7), (8, 3, 7), (8, 8, 7), (3, 8, 7), (5, 5, 5)])
    ) == "5.11"


def main():
    verify_oracle_asserts()
    suite = Suite(
        "HEISLAZY",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_TEXT)

    suite.add("02_tiny", "single_adjacent", pack([
        format_case(1, 1, 2, 1, [(3, 1, 1)]),
        format_case(1, 1, 2, 1, [(3, 1, 2)]),
        format_case(1, 1, 2, 1, [(3, 1, 10)]),
    ]))
    suite.add("02_tiny", "single_exact_zero_walk", pack([
        format_case(1, 1, 5, 1, [(2, 1, 3)]),
        format_case(1, 1, 4, 5, [(1, 2, 4)]),
    ]))
    suite.add("02_tiny", "single_zero_strength", pack([
        format_case(1, 1, 10, 10, [(5, 5, 0)]),
        format_case(10, 10, 1, 1, [(5, 5, 0)]),
    ]))
    suite.add("02_tiny", "single_overshoot_worse", pack([
        format_case(1, 1, 10, 1, [(2, 1, 100)]),
        format_case(1, 1, 10, 1, [(5, 1, 10)]),
        format_case(1, 1, 10, 1, [(5, 1, 11)]),
    ]))

    suite.add("03_boundary", "min_max_coords", pack([
        format_case(1, 1, 1000000000, 1000000000, [(500000000, 500000000, 707106781)]),
        format_case(1000000000, 1, 1, 1000000000, [(1, 1, 999999999)]),
        format_case(1, 1000000000, 1000000000, 1, [(1000000000, 1000000000, 1000000000)]),
        format_case(1, 1, 1000000000, 1, [(2, 1, 999999998)]),
        format_case(1, 1, 1000000000, 1, [(2, 1, 1000000000)]),
    ]))
    suite.add("03_boundary", "max_n_single_case", pack([
        make_full_relax_case(100),
        make_chain_case(100, 10, 2),
    ]))
    suite.add("03_boundary", "near_diagonal_corners", pack([
        format_case(1, 1, 1000000000, 1000000000, [(1000000000, 1, 1), (1, 1000000000, 1)]),
        format_case(1, 1, 2, 2, [(1000000000, 1000000000, 1414213561)]),
        format_case(1, 1, 2, 2, [(1000000000, 1000000000, 1414213562)]),
    ]))

    suite.add("04_structured", "collinear_chain", pack([
        make_chain_case(20, 10, 0),
        make_chain_case(20, 10, 3),
        make_chain_case(20, 10, 10),
    ]))
    ring_cats = []
    ring_seen = {(50, 50), (100, 100)}
    for angle_idx in range(100):
        px_r = 50 + int(round(20 * math.cos(angle_idx * math.pi / 16.0)))
        py_r = 50 + int(round(20 * math.sin(angle_idx * math.pi / 16.0)))
        if (px_r, py_r) not in ring_seen:
            ring_seen.add((px_r, py_r))
            ring_cats.append((px_r, py_r, 50))
        if len(ring_cats) == 20:
            break
    suite.add("04_structured", "circle_around_start", pack([
        format_case(50, 50, 100, 100, ring_cats)
    ]))
    suite.add("04_structured", "grid_equal_strength", pack([
        format_case(1, 1, 100, 100, [
            (10 + row * 10, 10 + col * 10, 15)
            for row in range(10) for col in range(10)
        ])
    ]))
    suite.add("04_structured", "alternating_strengths", pack([
        format_case(1, 1, 500, 1, [
            (1 + i * 5, 1 + (i % 2) * 3, 1 if i % 2 == 0 else 20)
            for i in range(1, 99)
        ])
    ]))
    suite.add("04_structured", "reversed_order", pack([
        format_case(100, 1, 1, 1, [
            (100 - i * 3, 1, 4) for i in range(1, 33)
        ]),
        format_case(1, 1, 100, 1, list(reversed([
            (1 + i * 3, 1, 4) for i in range(1, 33)
        ]))),
    ]))

    suite.add("05_adversarial", "full_100_hop_chain", pack([
        make_chain_case(100, 1000000, 0),
        make_chain_case(100, 1000000, 1),
        make_chain_case(100, 1000000, 500000),
    ]))
    suite.add("05_adversarial", "backwards_detour_wins", pack([
        format_case(10, 10, 1000, 10, [(5, 10, 995)]),
        format_case(100, 100, 100000, 100, [(1, 100, 99999), (500, 100, 100)]),
    ]))
    suite.add("05_adversarial", "overshoot_ladder", pack([
        format_case(1, 1, 1000000, 1, [
            (1 + i * 9000, 1, 9500) for i in range(1, 101)
        ])
    ]))
    suite.add("05_adversarial", "complete_graph_tight_ties", pack([
        make_zigzag_max_case(777, use_big_coords=True),
        make_zigzag_max_case(888, use_big_coords=True),
    ]))

    suite.random_cases(build_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive)

    max_in_cases = [make_zigzag_max_case(1000 + i, use_big_coords=False) for i in range(155)]
    suite.add("08_max_input", "bulk_155_max_n", pack(max_in_cases))

    max_out_cases = [
        format_case(1, 1, 1000000000, 1000000000 - (i % 500), [(1000000000, 1 + (i % 500), 1)])
        for i in range(3650)
    ]
    suite.add("09_max_output", "bulk_3650_large_out", pack(max_out_cases))

    suite.add("10_format", "blank_lines_and_spaces",
              "  1   10  10   20  10  \n\n   11  10   9   \n\n\n"
              "  2  1  1  12  1\n\n3 1 6\n\n8 1 5\n\n"
              "  -1   -1   -1   -1   -1  \n")
    suite.add("10_format", "crlf_line_endings",
              "1 10 10 20 10\r\n11 10 9\r\n1 12 12 1 1\r\n6 6 9\r\n-1 -1 -1 -1 -1\r\n",
              expected="1.00\n10.41\n", raw=True)

    suite.add("11_state", "repeated_mixed_sizes", pack([
        make_full_relax_case(100),
        format_case(1, 1, 2, 1, [(10, 10, 50)]),
        make_full_relax_case(100),
        format_case(1, 1, 1000000000, 1000000000, [(500000000, 500000000, 10)]),
        format_case(10, 10, 20, 10, [(11, 10, 9)]),
        make_chain_case(50, 100, 5),
        format_case(10, 10, 20, 10, [(11, 10, 9)]),
    ]))

    suite.add("12_numeric", "large_pythagorean_exact", pack([
        format_case(1, 1, 300000001, 400000001, [(1, 2, 500000000)]),
        format_case(1, 1, 600000001, 800000001, [(300000001, 400000001, 500000000)]),
        format_case(1, 1, 1000000000, 1000000000, [(1, 1000000000, 999999999)]),
        format_case(1, 1, 1000000000, 1000000000, [(1, 1000000000, 1000000000)]),
        format_case(1, 1, 1000000000, 1000000000, [(1, 1000000000, 1500000000)]),
        format_case(1, 1, 1000000000, 1000000000, [(1, 1000000000, 2000000000)]),
    ]))
    suite.add("12_numeric", "dist_sq_near_int64_max", pack([
        format_case(1, 1, 1000000000, 1000000000, [(1, 2, 1414213561)]),
        format_case(1, 1, 1000000000, 1000000000, [(1, 2, 1414213562)]),
        format_case(1000000000, 1, 1, 1000000000, [(500000000, 500000000, 707106781)]),
    ]))

    long_run_cases = [make_full_relax_case(100) for _ in range(180)]
    suite.add("13_long_run", "repeat_180_full_100_hop", pack(long_run_cases))

    extreme_cases = []
    for idx in range(150):
        rng_e = random.Random(50000 + idx)
        px = 1
        py = 1
        lx = 1000000000
        ly = 1000000000 - (idx % 17)
        used_e = {(px, py), (lx, ly)}
        cats = []
        while len(cats) < 100:
            pt = (rng_e.randint(1, 1000000000), rng_e.randint(1, 1000000000))
            if pt not in used_e:
                used_e.add(pt)
                cats.append(pt)
        cat_rows = [(cx, cy, rng_e.randint(900000000, 1000000000)) for cx, cy in cats]
        extreme_cases.append(format_case(px, py, lx, ly, cat_rows))
    suite.add("14_extreme", "combined_max_all_fields", pack(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline",
              "1 10 10 20 10\n11 10 9\n-1 -1 -1 -1 -1",
              expected="1.00\n", raw=True)
    suite.add("15_envelope", "leading_zeros_and_tabs",
              "001\t0010\t0010\t0020\t0010\n011\t010\t009\n-1\t-1\t-1\t-1\t-1\n")
    suite.add("15_envelope", "crlf_trailing_spaces_blanks",
              "\r\n  1 12 12 1 1   \r\n\t\r\n 6  6  9  \r\n   \r\n-1 -1 -1 -1 -1  ",
              expected="10.41\n", raw=True)

    suite.skip(
        "16_recursion",
        "Statement bounds N <= 100 catapults as a complete graph solved iteratively by Dijkstra with zero recursion."
    )

    mem_cases = [make_zigzag_max_case(9000 + i, use_big_coords=False) for i in range(180)]
    suite.add("17_memory", "max_node_array_180_cases", pack(mem_cases))

    prec_cancel = []
    for delta in range(1, 25):
        prec_cancel.append(format_case(1, 1, 1000000000, delta * 10000, [(1, 2, 999999999)]))
    suite.add("18_precision", "cancellation_at_1e9", pack(prec_cancel))
    prec_chain = [
        format_case(1, 1, 101, 101, [(1 + i, 1 + i, 1 if i % 2 == 0 else 2) for i in range(1, 100)]),
        format_case(1, 1, 101, 101, [(1 + i, 1 + i, 2 if i % 3 == 0 else 1) for i in range(1, 100)]),
    ]
    suite.add("18_precision", "irrational_100_step_chain", pack(prec_chain))
    prec_rational_cancel = [
        format_case(1, 1, 100, 100, [(6, 6, 10)]),
        format_case(1, 1, 11, 11, [(6, 6, 10)]),
        format_case(1, 1, 1000001, 1000001, [(6, 6, 1000)]),
    ]
    suite.add("18_precision", "mixed_magnitude_legs", pack(prec_rational_cancel))

    suite.skip(
        "19_collision",
        "Statement bounds N <= 100 distinct points on a plane indexed by dense arrays, with no hash table or keys."
    )

    suite.add("20_heuristic_trap", "nearest_catapult_is_trap", pack([
        format_case(1, 1, 100, 1, [(2, 1, 2), (10, 1, 90)]),
        format_case(1, 1, 100, 1, [(2, 1, 50), (3, 1, 97)]),
    ]))
    suite.add("20_heuristic_trap", "overshoot_beats_direct", pack([
        format_case(1, 1, 12, 1, [(3, 1, 6), (8, 1, 5)]),
        format_case(1, 1, 20, 1, [(5, 1, 9), (12, 1, 9)]),
    ]))
    suite.add("20_heuristic_trap", "detour_away_from_goal", pack([
        format_case(50, 50, 100, 50, [(40, 50, 60), (55, 50, 5)]),
        format_case(100, 100, 200, 200, [(50, 50, 212), (105, 105, 2)]),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, total in={report['total_input_bytes']}B, out={report['total_output_bytes']}B")


if __name__ == "__main__":
    main()
