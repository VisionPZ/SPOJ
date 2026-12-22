#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from decimal import Decimal, getcontext
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent
ROOT = KIT_DIR
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

getcontext().prec = 50

MAX_INPUT_BYTES = 240000
MAX_OUTPUT_BYTES = 16000


def parse_cases(text: str):
    tokens = text.split()
    idx = 0
    cases = []
    while idx < len(tokens):
        gate_count = int(tokens[idx])
        idx += 1
        if gate_count == 0:
            break
        start_x = Decimal(tokens[idx])
        start_y = Decimal(tokens[idx + 1])
        idx += 2
        gates = []
        for _ in range(gate_count):
            gate_y = Decimal(tokens[idx])
            left_x = Decimal(tokens[idx + 1])
            right_x = Decimal(tokens[idx + 2])
            idx += 3
            gates.append((gate_y, left_x, right_x))
        cases.append((start_x, start_y, gates))
    return cases


def dec_dist(ax: Decimal, ay: Decimal, bx: Decimal, by: Decimal) -> Decimal:
    dx = bx - ax
    dy = by - ay
    return (dx * dx + dy * dy).sqrt()


def oracle_case_dp_decimal(start_x: Decimal, start_y: Decimal, gates) -> float:
    gate_count = len(gates)
    points = [(start_x, start_y, -1)]
    for gate_idx, (gy, lx, rx) in enumerate(gates):
        points.append((lx, gy, gate_idx))
        points.append((rx, gy, gate_idx))
    total_pts = len(points)
    inf = Decimal("1e30")
    dist = [inf] * total_pts
    dist[0] = Decimal(0)
    last_y = gates[-1][0]
    best = inf
    for u in range(total_pts):
        du = dist[u]
        if du >= best:
            continue
        ux, uy, ug = points[u]
        if ug == gate_count - 1:
            if du < best:
                best = du
            continue
        lo_slope = Decimal("-1e30")
        hi_slope = Decimal("1e30")
        reached_end = True
        for k in range(ug + 1, gate_count):
            gy, lx, rx = gates[k]
            dy = uy - gy
            s_left = (lx - ux) / dy
            s_right = (rx - ux) / dy
            if k < gate_count - 1:
                if lo_slope <= s_left <= hi_slope:
                    cand = du + dec_dist(ux, uy, lx, gy)
                    idx_l = 1 + 2 * k
                    if cand < dist[idx_l]:
                        dist[idx_l] = cand
                if lo_slope <= s_right <= hi_slope:
                    cand = du + dec_dist(ux, uy, rx, gy)
                    idx_r = 2 + 2 * k
                    if cand < dist[idx_r]:
                        dist[idx_r] = cand
            if s_left > lo_slope:
                lo_slope = s_left
            if s_right < hi_slope:
                hi_slope = s_right
            if lo_slope > hi_slope:
                reached_end = False
                break
        if reached_end:
            dy_end = uy - last_y
            x_lo = ux + lo_slope * dy_end
            x_hi = ux + hi_slope * dy_end
            if ux < x_lo:
                x_best = x_lo
            elif ux > x_hi:
                x_best = x_hi
            else:
                x_best = ux
            cand = du + dec_dist(ux, uy, x_best, last_y)
            if cand < best:
                best = cand
    return float(best)


def oracle_case_dp_float(start_x: float, start_y: float, gates) -> float:
    gate_count = len(gates)
    points = [(start_x, start_y, -1)]
    for gate_idx, (gy, lx, rx) in enumerate(gates):
        points.append((lx, gy, gate_idx))
        points.append((rx, gy, gate_idx))
    total_pts = len(points)
    inf = 1e300
    dist = [inf] * total_pts
    dist[0] = 0.0
    last_y = gates[-1][0]
    best = inf
    hypot = math.hypot
    for u in range(total_pts):
        du = dist[u]
        if du >= best:
            continue
        ux, uy, ug = points[u]
        if ug == gate_count - 1:
            if du < best:
                best = du
            continue
        lo_slope = -1e300
        hi_slope = 1e300
        reached_end = True
        for k in range(ug + 1, gate_count):
            gy, lx, rx = gates[k]
            dy = uy - gy
            inv_dy = 1.0 / dy
            s_left = (lx - ux) * inv_dy
            s_right = (rx - ux) * inv_dy
            if k < gate_count - 1:
                if lo_slope <= s_left <= hi_slope:
                    cand = du + hypot(lx - ux, dy)
                    idx_l = 1 + 2 * k
                    if cand < dist[idx_l]:
                        dist[idx_l] = cand
                if lo_slope <= s_right <= hi_slope:
                    cand = du + hypot(rx - ux, dy)
                    idx_r = 2 + 2 * k
                    if cand < dist[idx_r]:
                        dist[idx_r] = cand
            if s_left > lo_slope:
                lo_slope = s_left
            if s_right < hi_slope:
                hi_slope = s_right
            if lo_slope > hi_slope:
                reached_end = False
                break
        if reached_end:
            dy_end = uy - last_y
            x_lo = ux + lo_slope * dy_end
            x_hi = ux + hi_slope * dy_end
            if ux < x_lo:
                x_best = x_lo
            elif ux > x_hi:
                x_best = x_hi
            else:
                x_best = ux
            cand = du + hypot(x_best - ux, dy_end)
            if cand < best:
                best = cand
    return best


def oracle(text: str) -> str:
    lines = []
    for sx, sy, gates in parse_cases(text):
        if len(gates) <= 80:
            ans = oracle_case_dp_decimal(sx, sy, gates)
        else:
            fgates = [(float(gy), float(lx), float(rx)) for gy, lx, rx in gates]
            ans = oracle_case_dp_float(float(sx), float(sy), fgates)
        lines.append(f"{ans:.11f}")
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_num(value: float, digits: int = 6) -> str:
    if digits == 0:
        v = int(round(value))
        return "0" if v == 0 else str(v)
    text = f"{value:.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def fmt_case(sx, sy, gates, trailing_blank: bool = True, sep: str = " ", nl: str = "\n") -> str:
    rows = [f"{len(gates)}{nl}", f"{sx}{sep}{sy}{nl}"]
    for gy, lx, rx in gates:
        rows.append(f"{gy}{sep}{lx}{sep}{rx}{nl}")
    if trailing_blank:
        rows.append(nl)
    return "".join(rows)


def build_input(cases, nl: str = "\n", trailing_nl: bool = True) -> str:
    body = "".join(cases) + "0"
    return body + nl if trailing_nl else body


def make_zigzag(n: int, x_lo: float = -500000.0, x_hi: float = 500000.0, gap: float = 1.0, y_top: float = 500000.0, y_step: float = 1000.0):
    gates = []
    for idx in range(n):
        y = y_top - (idx + 1) * y_step
        if idx % 2 == 0:
            gates.append((fmt_num(y), fmt_num(x_hi - gap), fmt_num(x_hi)))
        else:
            gates.append((fmt_num(y), fmt_num(x_lo), fmt_num(x_lo + gap)))
    return gates


def make_random_case(rng: random.Random, n: int, coord_bound: float = 500000.0, use_floats: bool = True):
    y_vals = sorted(
        [rng.uniform(-coord_bound, coord_bound) if use_floats else float(rng.randint(-int(coord_bound), int(coord_bound))) for _ in range(n + 1)],
        reverse=True,
    )
    for i in range(1, n + 1):
        min_gap = 0.001 if use_floats else 1.0
        if y_vals[i] >= y_vals[i - 1] - min_gap:
            y_vals[i] = y_vals[i - 1] - rng.uniform(min_gap, min_gap * 10.0)
    if y_vals[-1] < -coord_bound:
        shift = -coord_bound - y_vals[-1]
        if y_vals[0] + shift <= coord_bound:
            y_vals = [v + shift for v in y_vals]
        else:
            span = (2.0 * coord_bound) / (n + 1)
            y_vals = [coord_bound - i * span for i in range(n + 1)]
    if not use_floats:
        y_ints = [int(round(v)) for v in y_vals]
        for i in range(1, n + 1):
            if y_ints[i] >= y_ints[i - 1]:
                y_ints[i] = y_ints[i - 1] - 1
        if y_ints[-1] < -int(coord_bound):
            shift = -int(coord_bound) - y_ints[-1]
            y_ints = [v + shift for v in y_ints]
        y_vals = [float(v) for v in y_ints]
    sx = rng.uniform(-coord_bound, coord_bound) if use_floats else float(rng.randint(-int(coord_bound), int(coord_bound)))
    gates = []
    mode = rng.randint(0, 3)
    for i in range(n):
        if mode == 0:
            a = rng.uniform(-coord_bound, coord_bound)
            b = rng.uniform(-coord_bound, coord_bound)
            lx, rx = (a, b) if a < b else (b, a)
        elif mode == 1:
            center = rng.uniform(-coord_bound * 0.8, coord_bound * 0.8)
            width = rng.uniform(0.01, coord_bound * 0.1)
            lx = max(-coord_bound, center - width)
            rx = min(coord_bound, center + width)
        elif mode == 2:
            if i % 2 == 0:
                lx = rng.uniform(0.0, coord_bound * 0.9)
                rx = rng.uniform(lx + 0.1, coord_bound)
            else:
                rx = rng.uniform(-coord_bound * 0.9, 0.0)
                lx = rng.uniform(-coord_bound, rx - 0.1)
        else:
            width = rng.uniform(1.0, 200.0)
            lx = rng.uniform(-coord_bound, coord_bound - width)
            rx = lx + width
        if use_floats:
            if rx - lx < 1e-5:
                rx = min(coord_bound, lx + 1.0)
                if rx - lx < 1e-5:
                    lx = rx - 1.0
            gates.append((fmt_num(y_vals[i + 1], 6), fmt_num(lx, 6), fmt_num(rx, 6)))
        else:
            li = int(round(lx))
            ri = int(round(rx))
            if ri <= li:
                ri = min(int(coord_bound), li + 1)
                if ri <= li:
                    li = ri - 1
            gates.append((fmt_num(y_vals[i + 1], 0), str(li), str(ri)))
    digits = 6 if use_floats else 0
    return fmt_num(sx, digits), fmt_num(y_vals[0], digits), gates


def check_oracle_asserts():
    sample_text = "2\n0 2\n1 1 2\n0 0.5 3\n\n3\n0 4\n3 1 2\n2 -1 0\n1 1 2\n\n0\n"
    got_sample = oracle(sample_text).strip().splitlines()
    assert got_sample == ["2.41421356237", "4.24264068712"], got_sample

    vertical = oracle("3\n5 10\n7 0 10\n4 2 8\n1 5 6\n\n0\n").strip()
    assert abs(float(vertical) - 9.0) < 1e-10, vertical

    single_right = oracle("1\n0 5\n2 4 10\n\n0\n").strip()
    assert abs(float(single_right) - 5.0) < 1e-10, single_right

    wrap_left_finish = oracle("2\n0 4\n3 10 20\n2 0 5\n\n0\n").strip()
    expected = math.hypot(10.0, -1.0) + math.hypot(-5.0, -1.0)
    assert abs(float(wrap_left_finish) - expected) < 1e-10, (wrap_left_finish, expected)

    wrap_stop_vertical = oracle("2\n0 4\n3 10 20\n2 0 12\n\n0\n").strip()
    expected2 = math.hypot(10.0, -1.0) + 1.0
    assert abs(float(wrap_stop_vertical) - expected2) < 1e-10, (wrap_stop_vertical, expected2)


def main():
    check_oracle_asserts()
    suite = Suite(
        "SLALOM2",
        oracle,
        KIT_DIR,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n0 2\n1 1 2\n0 0.5 3\n\n3\n0 4\n3 1 2\n2 -1 0\n1 1 2\n\n0\n")

    suite.add("02_tiny", "n1_vertical", build_input([fmt_case("0", "1", [("0", "-1", "1")])]))
    suite.add("02_tiny", "n1_left_pole", build_input([fmt_case("0", "1", [("0", "3", "4")])]))
    suite.add("02_tiny", "n1_right_pole", build_input([fmt_case("0", "1", [("0", "-4", "-3")])]))
    suite.add("02_tiny", "n1_on_edge_l", build_input([fmt_case("2", "5", [("1", "2", "10")])]))
    suite.add("02_tiny", "n1_on_edge_r", build_input([fmt_case("10", "5", [("1", "2", "10")])]))
    suite.add("02_tiny", "n2_narrow", build_input([fmt_case("0", "2", [("1", "0", "0.0001"), ("0", "0", "0.0001")])]))

    suite.add("03_boundary", "full_span_n1", build_input([fmt_case("-500000", "500000", [("-500000", "499999", "500000")])]))
    suite.add("03_boundary", "full_span_rev", build_input([fmt_case("500000", "500000", [("-500000", "-500000", "-499999")])]))
    suite.add("03_boundary", "tiny_gap_x", build_input([fmt_case("0", "10", [("5", "1", "1.000001"), ("0", "-1.000001", "-1")])]))
    suite.add("03_boundary", "tiny_gap_y", build_input([fmt_case("0", "0", [("-0.000001", "100", "200"), ("-0.000002", "-200", "-100")])]))
    suite.add("03_boundary", "max_n_1000", build_input([fmt_case("0", "500000", [(fmt_num(500000.0 - (i + 1) * 1000.0), "-1", "1") for i in range(1000)])]))

    suite.add("04_structured", "vertical_aligned", build_input([fmt_case("5", "100", [(fmt_num(99 - i), "0", "10") for i in range(40)])]))
    suite.add("04_structured", "stair_right", build_input([fmt_case("0", "50", [(fmt_num(49 - i), fmt_num(i * 2), fmt_num(i * 2 + 1)) for i in range(40)])]))
    suite.add("04_structured", "stair_left", build_input([fmt_case("0", "50", [(fmt_num(49 - i), fmt_num(-i * 2 - 1), fmt_num(-i * 2)) for i in range(40)])]))
    suite.add("04_structured", "narrowing", build_input([fmt_case("0", "60", [(fmt_num(59 - i), fmt_num(-100 + i * 2), fmt_num(100 - i * 2)) for i in range(40)])]))
    suite.add("04_structured", "widening", build_input([fmt_case("0", "60", [(fmt_num(59 - i), fmt_num(-1 - i * 2), fmt_num(1 + i * 2)) for i in range(40)])]))
    suite.add("04_structured", "zigzag_40", build_input([fmt_case("0", "100", make_zigzag(40, -100, 100, 1, 100, 2))]))
    suite.add("04_structured", "constant_left", build_input([fmt_case("10", "50", [(fmt_num(49 - i), "0", fmt_num(1 + (i % 5) * 10)) for i in range(30)])]))
    suite.add("04_structured", "constant_right", build_input([fmt_case("-10", "50", [(fmt_num(49 - i), fmt_num(-1 - (i % 5) * 10), "0") for i in range(30)])]))

    suite.add("05_adversarial", "bulge_west_to_endpoint", build_input([fmt_case("0", "10", [("9", "50", "60"), ("8", "70", "80"), ("5", "65", "66"), ("0", "0", "10")])]))
    suite.add("05_adversarial", "bulge_east_to_endpoint", build_input([fmt_case("0", "10", [("9", "-60", "-50"), ("8", "-80", "-70"), ("5", "-66", "-65"), ("0", "-10", "0")])]))
    suite.add("05_adversarial", "bulge_west_to_vertical", build_input([fmt_case("0", "10", [("9", "20", "30"), ("8", "40", "50"), ("5", "10", "60"), ("0", "0", "45")])]))
    suite.add("05_adversarial", "bulge_east_to_vertical", build_input([fmt_case("0", "10", [("9", "-30", "-20"), ("8", "-50", "-40"), ("5", "-60", "-10"), ("0", "-45", "0")])]))
    suite.add("05_adversarial", "pop_both_chains", build_input([fmt_case("0", "20", [("19", "-10", "10"), ("18", "-20", "20"), ("17", "-1", "1"), ("16", "50", "60"), ("15", "-60", "-50"), ("14", "0", "0.5")])]))
    suite.add("05_adversarial", "wide_open_1000", build_input([fmt_case("0", "500000", [(fmt_num(500000.0 - (i + 1) * 1000.0), "-500000", "500000") for i in range(1000)])]))
    suite.add("05_adversarial", "spiral_narrow_wide", build_input([fmt_case("0", "100", [
        ("90", "1", "2"), ("80", "3", "5"), ("70", "6", "10"), ("60", "8", "15"),
        ("50", "5", "20"), ("40", "-10", "18"), ("30", "-20", "16"), ("20", "-30", "12"),
        ("10", "-40", "5"), ("0", "-50", "-10"),
    ])]))
    suite.add("05_adversarial", "convex_west_wall", build_input([fmt_case("0", "100", [
        (fmt_num(99 - i), fmt_num(20.0 * math.sin(i * 0.25)), fmt_num(20.0 * math.sin(i * 0.25) + 30.0))
        for i in range(50)
    ])]))

    def make_random_block(rng: random.Random, per_seed: int) -> str:
        cases = []
        for idx in range(per_seed):
            if idx < 10:
                n = rng.randint(1, 5)
            elif idx < 22:
                n = rng.randint(6, 25)
            else:
                n = rng.randint(26, 60)
            use_floats = (idx % 3 != 0)
            bound = 500000.0 if idx % 4 == 0 else (100.0 if idx % 4 == 1 else 10000.0)
            sx, sy, gates = make_random_case(rng, n, coord_bound=bound, use_floats=use_floats)
            cases.append(fmt_case(sx, sy, gates))
        return build_input(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=30)

    def make_exhaustive():
        items = []
        positions = [(-2, -1), (0, 1), (2, 3)]
        for idx_a, (la, ra) in enumerate(positions):
            for idx_b, (lb, rb) in enumerate(positions):
                for idx_c, (lc, rc) in enumerate(positions):
                    label = f"g{idx_a}{idx_b}{idx_c}"
                    gates = [("2", str(la), str(ra)), ("1", str(lb), str(rb)), ("0", str(lc), str(rc))]
                    items.append((label, build_input([fmt_case("0", "3", gates)])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = []
    for cidx in range(6):
        gates = []
        for i in range(1000):
            y = 499999.123456 - i * 999.123456
            if i % 2 == 0:
                lx = -499999.654321 + cidx * 17.123456
                rx = -499998.123456 + cidx * 17.123456
            else:
                lx = 499998.123456 - cidx * 17.123456
                rx = 499999.654321 - cidx * 17.123456
            gates.append((f"{y:.6f}", f"{lx:.6f}", f"{rx:.6f}"))
        max_in_cases.append(fmt_case(f"{(-100000.123456 + cidx * 10000):.6f}", "500000.000000", gates))
    suite.add("08_max_input", "six_full_1000", build_input(max_in_cases))

    out_rng = random.Random(20260909)
    max_out_cases = []
    for idx in range(1000):
        n = 1 if idx % 2 == 0 else 2
        sx, sy, gates = make_random_case(out_rng, n, coord_bound=500000.0, use_floats=True)
        max_out_cases.append(fmt_case(sx, sy, gates))
    suite.add("09_max_output", "thousand_cases", build_input(max_out_cases))

    suite.add("10_format", "extra_blanks_spaces", (
        "  2   \n\n  0   2  \n  1  1  2  \n  0  0.5  3  \n\n\n"
        "3\n0 4\n3 1 2\n2 -1 0\n1 1 2\n0\n"
    ))
    suite.add("10_format", "no_blank_between", (
        "1\n0 2\n1 1 2\n2\n0 4\n3 1 2\n2 -1 0\n0\n"
    ))

    state_cases = [
        fmt_case("0", "10", [("9", "50", "60"), ("8", "-50", "-40"), ("7", "40", "50")]),
        fmt_case("0", "10", [("5", "-1", "1")]),
        fmt_case("100", "200", [("150", "10", "20"), ("100", "150", "160"), ("50", "0", "200")]),
        fmt_case("-500000", "500000", [("-500000", "499999", "500000")]),
        fmt_case("0", "100", make_zigzag(20, -100, 100, 0.5, 100, 4)),
    ] * 12
    suite.add("11_state", "mixed_sequence", build_input(state_cases))

    suite.add("12_numeric", "max_total_length", build_input([fmt_case("-500000", "500000", make_zigzag(1000, -500000, 500000, 0.0001, 500000, 1000))]))
    suite.add("12_numeric", "neg_zero_and_zero", build_input([fmt_case("-0.0", "1.0", [("0.0", "-0.0", "1.0"), ("-1.0", "-1.0", "-0.0")])]))
    suite.add("12_numeric", "tiny_delta", build_input([fmt_case("0", "0.000001", [("0", "0", "0.000001"), ("-0.000001", "0.000001", "0.000002")])]))

    long_cases = []
    for cidx in range(5):
        gates = make_zigzag(1000, -499000 + cidx * 100, 499000 - cidx * 100, 1.5, 500000, 999)
        long_cases.append(fmt_case(fmt_num(cidx * 1000.0), "500000", gates))
    suite.add("13_long_run", "five_zigzag_1000", build_input(long_cases))

    ext_rng = random.Random(20261414)
    ext_gates = []
    for i in range(1000):
        y = 500000.0 - (i + 1) * 999.999
        if i % 2 == 0:
            rx = 500000.0
            lx = 500000.0 - ext_rng.uniform(0.001, 100.0)
        else:
            lx = -500000.0
            rx = -500000.0 + ext_rng.uniform(0.001, 100.0)
        ext_gates.append((f"{y:.6f}", f"{lx:.6f}", f"{rx:.6f}"))
    suite.add("14_extreme", "combined_maxima", build_input([fmt_case("-500000.000000", "500000.000000", ext_gates)]))

    env_text = (
        "0002\r\n"
        "000.000\t+002.00\r\n"
        "1.0e0\t1\t2.000000   \r\n"
        "0\t.5\t3e0\r\n"
        "\r\n"
        "2\r\n"
        "0\t4\r\n"
        "3.0\t1.5e-3\t2.5E-2\r\n"
        "2.0\t-1e1\t-1e0\r\n"
        "\r\n"
        "0"
    )
    suite.add("15_envelope", "crlf_tabs_sci_eof", env_text, raw=True, expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "SLALOM2 processes strictly decreasing horizontal gates iteratively with a monotone deque funnel and no recursion.",
    )
    suite.skip(
        "17_memory",
        "Maximum n=1000 fits in two fixed point arrays of length 1005 (~32 KB total) with no dynamic allocation per case.",
    )

    collinear_gates = [(fmt_num(1000 - i), fmt_num(i * 1.0 - 1.0), fmt_num(i * 1.0 + 1.0)) for i in range(60)]
    suite.add("18_precision", "collinear_chain", build_input([fmt_case("0", "1001", collinear_gates)]))
    near_collinear = [
        (fmt_num(500000.0 - (i + 1) * 1000.0), f"{(i * 1000.0 + (1e-5 if i % 2 == 0 else -1e-5)):.8f}", f"{(i * 1000.0 + 10.0):.8f}")
        for i in range(60)
    ]
    suite.add("18_precision", "near_collinear_large", build_input([fmt_case("0", "500000", near_collinear)]))
    suite.add("18_precision", "rounding_half_ties", build_input([
        fmt_case("0", "1.5", [("0", "-1", "1")]),
        fmt_case("0", "3.5", [("0.5", "3", "4")]),
        fmt_case("0", "1", [("0", "0.5", "1.5")]),
    ]))
    suite.add("18_precision", "tiny_dy_huge_dx", build_input([
        fmt_case("-500000", "1.0", [
            ("0.99999", "499999.99999", "500000"),
            ("0.99998", "-500000", "-499999.99999"),
            ("0.99997", "499999.99999", "500000"),
        ])
    ]))

    suite.skip(
        "19_collision",
        "SLALOM2 processes gates sequentially in flat arrays with no hash tables or keyed lookups that could collide.",
    )

    suite.add("20_heuristic_trap", "greedy_vertical_fails", build_input([
        fmt_case("0", "10", [
            ("9", "-100", "100"),
            ("8", "-100", "100"),
            ("1", "99", "100"),
            ("0", "99", "100"),
        ])
    ]))
    suite.add("20_heuristic_trap", "greedy_closest_fails", build_input([
        fmt_case("0", "10", [
            ("9", "0", "100"),
            ("8", "99", "100"),
            ("7", "-100", "-99"),
            ("6", "99", "100"),
        ])
    ]))
    suite.add("20_heuristic_trap", "greedy_midpoint_fails", build_input([
        fmt_case("0", "10", [
            ("9", "0", "1000"),
            ("8", "0", "1"),
            ("7", "0", "1000"),
            ("6", "0", "1"),
        ])
    ]))
    suite.add("20_heuristic_trap", "finish_endpoint_fails", build_input([
        fmt_case("5", "10", [
            ("8", "0", "10"),
            ("5", "2", "8"),
            ("0", "0", "10"),
        ])
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
