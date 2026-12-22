#!/usr/bin/env python3
from fractions import Fraction
from operator import mul
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 24000
MAX_OUTPUT_BYTES = 900
MAX_T = 100


def parse_cases(text):
    tokens = text.split()
    cases = []
    pos = 0
    while pos < len(tokens):
        m = int(tokens[pos])
        pos += 1
        if m == 0:
            break
        values = [int(tokens[pos + i]) for i in range(m + 1)]
        pos += m + 1
        period = int(tokens[pos])
        modulus = int(tokens[pos + 1])
        pos += 2
        assert 1 <= m <= 80
        assert all(0 <= v <= m for v in values)
        assert 1 <= period <= 5000
        assert 2 <= modulus <= 10000
        cases.append((m, values, period, modulus))
    return cases


def format_case(values, period, modulus):
    m = len(values) - 1
    return f"{m}\n{' '.join(str(v) for v in values)}\n{period} {modulus}"


def format_block(items):
    return "\n\n".join(format_case(v, n, mod) for v, n, mod in items) + "\n\n0\n"


def cycle_fixed_count(next_map, steps):
    node_count = len(next_map)
    state = [0] * node_count
    depth = [0] * node_count
    total = 0
    for start in range(node_count):
        if state[start] != 0 or next_map[start] < 0:
            continue
        path = []
        cur = start
        while cur >= 0 and state[cur] == 0:
            state[cur] = 1
            depth[cur] = len(path)
            path.append(cur)
            cur = next_map[cur]
        if cur >= 0 and state[cur] == 1:
            cyc_len = len(path) - depth[cur]
            if steps % cyc_len == 0:
                total += cyc_len
        for node in path:
            state[node] = 2
    return total


def has_infinity_dfs(values, period):
    m = len(values) - 1
    nxt = [-1] * m
    slope = [0] * m
    for i in range(m):
        diff = values[i + 1] - values[i]
        if diff == 1 or diff == -1:
            nxt[i] = values[i] if values[i] < values[i + 1] else values[i + 1]
            slope[i] = diff
    state = [0] * m
    depth = [0] * m
    prefix_sign = [1] * m
    for start in range(m):
        if state[start] != 0 or nxt[start] < 0:
            continue
        path = []
        cur = start
        sign = 1
        while cur >= 0 and state[cur] == 0:
            state[cur] = 1
            depth[cur] = len(path)
            prefix_sign[cur] = sign
            path.append(cur)
            sign *= slope[cur]
            cur = nxt[cur]
        if cur >= 0 and state[cur] == 1:
            cyc_len = len(path) - depth[cur]
            cyc_sign = sign * prefix_sign[cur]
            if period % cyc_len == 0 and (cyc_sign == 1 or (period // cyc_len) % 2 == 0):
                return True
        for node in path:
            state[node] = 2
    return False


def mat_mul_mod(left, right, size, modulus):
    right_t = list(zip(*right))
    return [[sum(map(mul, row, col)) % modulus for col in right_t] for row in left]


_ORACLE_CACHE = {}


def solve_oracle(values, period, modulus):
    key = (tuple(values), period, modulus)
    cached = _ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    if has_infinity_dfs(values, period):
        _ORACLE_CACHE[key] = "Infinity"
        return "Infinity"
    m = len(values) - 1
    adj = [[0] * m for _ in range(m)]
    for i in range(m):
        low = values[i]
        high = values[i + 1]
        if low > high:
            low, high = high, low
        for j in range(low, high):
            adj[i][j] = 1
    exp = period
    res = None
    base = adj
    while exp > 0:
        if exp & 1:
            res = base if res is None else mat_mul_mod(res, base, m, modulus)
        exp >>= 1
        if exp > 0:
            base = mat_mul_mod(base, base, m, modulus)
    interval_trace = sum(res[i][i] for i in range(m)) % modulus

    ray_next = [-1] * (2 * m)
    for i in range(m):
        start_val = values[i]
        end_val = values[i + 1]
        if start_val < end_val:
            ray_next[2 * i] = 2 * start_val
            ray_next[2 * i + 1] = 2 * (end_val - 1) + 1
        elif start_val > end_val:
            ray_next[2 * i] = 2 * (start_val - 1) + 1
            ray_next[2 * i + 1] = 2 * end_val
    ray_trace = cycle_fixed_count(ray_next, period) % modulus
    int_fixed = cycle_fixed_count(values, period) % modulus
    ans = str((interval_trace - ray_trace + int_fixed) % modulus)
    _ORACLE_CACHE[key] = ans
    return ans


def solve_exact_fraction(values, period, modulus):
    m = len(values) - 1
    segments = [(Fraction(i), Fraction(i + 1), Fraction(values[i]), Fraction(values[i + 1])) for i in range(m)]
    for _ in range(period - 1):
        next_segments = []
        for x0, x1, y0, y1 in segments:
            if y0 == y1:
                idx = int(y0)
                val = Fraction(values[idx])
                next_segments.append((x0, x1, val, val))
            else:
                low, high = (y0, y1) if y0 < y1 else (y1, y0)
                knots = [low]
                k = int(low) + 1
                while k < high:
                    knots.append(Fraction(k))
                    k += 1
                knots.append(high)
                if y0 > y1:
                    knots.reverse()
                span_y = y1 - y0
                span_x = x1 - x0
                for a, b in zip(knots, knots[1:]):
                    xa = x0 + (a - y0) / span_y * span_x
                    xb = x0 + (b - y0) / span_y * span_x
                    seg_idx = int(min(a, b))
                    slope = values[seg_idx + 1] - values[seg_idx]
                    fa = values[seg_idx] + (a - seg_idx) * slope
                    fb = values[seg_idx] + (b - seg_idx) * slope
                    next_segments.append((xa, xb, fa, fb))
        segments = next_segments
    roots = set()
    for x0, x1, y0, y1 in segments:
        d0 = y0 - x0
        d1 = y1 - x1
        if d0 == 0 and d1 == 0:
            return "Infinity"
        if d0 == 0:
            roots.add(x0)
        elif d1 == 0:
            roots.add(x1)
        elif (d0 < 0 < d1) or (d0 > 0 > d1):
            roots.add(x0 + (-d0) / (d1 - d0) * (x1 - x0))
    return str(len(roots) % modulus)


def oracle(text):
    lines = []
    for _, values, period, modulus in parse_cases(text):
        lines.append(solve_oracle(values, period, modulus))
    return "\n".join(lines) + ("\n" if lines else "")


def verify_exact():
    for v0 in range(2):
        for v1 in range(2):
            vals = [v0, v1]
            for period in range(1, 7):
                for modulus in (2, 7):
                    assert solve_oracle(vals, period, modulus) == solve_exact_fraction(vals, period, modulus)
    for v0 in range(3):
        for v1 in range(3):
            for v2 in range(3):
                vals = [v0, v1, v2]
                for period in (1, 2, 3):
                    assert solve_oracle(vals, period, 137) == solve_exact_fraction(vals, period, 137)
    rng = random.Random(20261222)
    for _ in range(120):
        m = rng.randint(2, 5)
        vals = [rng.randint(0, m) for _ in range(m + 1)]
        period = rng.randint(1, 3)
        modulus = rng.randint(2, 1000)
        assert solve_oracle(vals, period, modulus) == solve_exact_fraction(vals, period, modulus)
    assert solve_oracle([2, 0, 2], 2, 10) == "4"
    assert solve_oracle([0, 1, 3, 2], 1, 137) == "Infinity"
    assert solve_oracle([2, 3, 0, 3], 20, 10000) == "9074"


def make_dense_map(rng, m):
    vals = []
    for i in range(m + 1):
        if i % 2 == 0:
            vals.append(rng.randint(0, min(m, 5)))
        else:
            vals.append(rng.randint(max(0, m - 5), m))
    if m == 80:
        vals[0] = rng.randint(10, 20)
        vals[m] = rng.randint(60, 70)
        for i in range(2, m, 2):
            vals[i] = rng.randint(10, 18)
    return vals


def make_max_non_inf_case(rng, idx, period=5000, modulus=10000):
    m = 80
    vals = [rng.randint(10, 22) if i % 2 == 0 else rng.randint(58, 80) for i in range(m + 1)]
    vals[idx % 20] = 10 + (idx % 11)
    vals[m - (idx % 20)] = 70 + (idx % 11)
    return (vals, period, modulus)


def make_max_inf_case(idx):
    m = 80
    vals = [(i + 1) % m if i < m else 1 for i in range(m + 1)]
    shift = idx % 10
    for i in range(m + 1):
        vals[i] = (i + shift) % (m + 1)
    vals[0] = 1
    vals[1] = 0
    vals[2] = 1
    period = 2 * (1 + (idx % 20))
    return (vals, period, 10000)


def make_random_block(rng, count):
    items = []
    for _ in range(count):
        mode = rng.randint(0, 9)
        if mode < 4:
            m = rng.randint(1, 10)
            period = rng.randint(1, 20)
        elif mode < 8:
            m = rng.randint(11, 40)
            period = rng.randint(1, 500)
        else:
            m = rng.randint(41, 80)
            period = rng.randint(1, 5000)
        if mode == 0:
            vals = [rng.randint(0, m) for _ in range(m + 1)]
        elif mode == 1:
            vals = [max(0, min(m, i + rng.choice([-1, 0, 1]))) for i in range(m + 1)]
        elif mode == 2:
            vals = [rng.choice([0, m // 2, m]) for _ in range(m + 1)]
        else:
            vals = [rng.randint(0, m) for _ in range(m + 1)]
        modulus = rng.randint(2, 10000)
        items.append((vals, period, modulus))
    return format_block(items)


def build_suite():
    verify_exact()
    suite = Suite(
        "PERIODIC",
        oracle,
        root=HERE,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    rng = random.Random(20260707)

    suite.sample("2\n2 0 2\n2 10\n\n3\n0 1 3 2\n1 137\n\n3\n2 3 0 3\n20 10000\n\n0\n")

    suite.add("02_tiny", "m1_all_maps", format_block([
        ([0, 0], 1, 10),
        ([0, 1], 1, 10),
        ([1, 0], 1, 10),
        ([1, 0], 2, 10),
        ([1, 0], 3, 10),
        ([1, 1], 1, 10),
        ([1, 1], 5, 2),
    ]))
    suite.add("02_tiny", "m2_degenerate", format_block([
        ([0, 0, 0], 1, 2),
        ([2, 2, 2], 5000, 10000),
        ([1, 1, 1], 1, 3),
        ([0, 1, 2], 5000, 9999),
        ([2, 1, 0], 1, 100),
        ([2, 1, 0], 2, 100),
    ]))

    suite.add("03_boundary", "extremes", format_block([
        ([0, 0], 5000, 2),
        ([1, 0], 4999, 10000),
        ([1, 0], 5000, 10000),
        ([0] * 81, 1, 2),
        ([0] * 81, 5000, 10000),
        ([80] * 81, 5000, 9999),
        (list(range(81)), 1, 2),
        (list(range(80, -1, -1)), 1, 10000),
        (list(range(80, -1, -1)), 2, 10000),
        (list(range(80, -1, -1)), 4999, 9999),
        (list(range(80, -1, -1)), 5000, 9999),
        ([0 if i % 2 == 0 else 80 for i in range(81)], 1, 10000),
        ([0 if i % 2 == 0 else 80 for i in range(81)], 5000, 2),
    ]))

    suite.add("04_structured", "patterns", format_block([
        ([0, 0, 2, 4, 0], 1, 100),
        ([0, 0, 2, 4, 0], 2, 100),
        ([0, 1, 2, 2, 4], 1, 100),
        ([0, 1, 2, 2, 4], 5, 100),
        ([1, 2, 3, 0, 0], 1, 100),
        ([1, 2, 3, 0, 0], 3, 100),
        ([1, 2, 3, 0, 0], 6, 100),
        ([1, 2, 3, 1, 0], 3, 100),
        ([1, 2, 3, 1, 0], 6, 100),
        ([0, 2, 0, 2, 0, 2], 1, 100),
        ([0, 2, 0, 2, 0, 2], 10, 10000),
        ([2, 2, 4, 4, 0, 0], 4, 9999),
        ([0, 1, 1, 2, 2, 3, 3, 4], 7, 100),
        ([4, 3, 3, 2, 2, 1, 1, 0], 7, 100),
    ]))

    cycle_80_flip = [((i + 1) % 81) for i in range(81)]
    cycle_80_flip[80] = 79
    cycle_80_flip[79] = 80
    saw_80 = [0 if i % 2 == 0 else 80 for i in range(81)]
    wrap_neg_case = [0, 0, 2, 4, 6, 8, 8, 8, 0]
    adv_items = [
        (make_dense_map(rng, 80), 4095, 9999),
        (make_dense_map(rng, 80), 4991, 10000),
        (make_dense_map(rng, 80), 5000, 9999),
        (saw_80, 5000, 9999),
        (saw_80, 4095, 10000),
        (cycle_80_flip, 79, 10000),
        (cycle_80_flip, 80, 10000),
        (cycle_80_flip, 160, 10000),
        (cycle_80_flip, 4880, 9999),
        (cycle_80_flip, 4960, 9999),
        (wrap_neg_case, 1, 2),
        (wrap_neg_case, 2, 3),
        ([0, 0, 2, 4, 0], 1, 3),
        ([2, 0, 2], 2, 2),
        ([2, 0, 2], 2, 4),
    ]
    suite.add("05_adversarial", "dense_and_cycles", format_block(adv_items))

    suite.random_cases(make_random_block, seeds=32, per_seed=10)

    def make_exhaustive():
        items = []
        for idx, (v0, v1, v2) in enumerate(
            (a, b, c) for a in range(3) for b in range(3) for c in range(3)
        ):
            items.append((f"m2_{idx:02d}", format_block([
                ([v0, v1, v2], 1, 137),
                ([v0, v1, v2], 2, 137),
                ([v0, v1, v2], 3, 137),
            ])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_items = [make_max_non_inf_case(rng, idx, 5000, 10000) for idx in range(MAX_T)]
    suite.add("08_max_input", "t100_m80_n5000", format_block(max_in_items))

    max_out_items = [make_max_inf_case(idx) for idx in range(MAX_T)]
    suite.add("09_max_output", "t100_infinity", format_block(max_out_items))

    suite.add("10_format", "blank_lines_spaces", (
        "\n\n   2   \n  2   0   2  \n  2    10  \n\n\n"
        "3\n   0 1\t3 2\n1   137\n\n"
        "  3\n2 3 0 3\n  20  10000  \n\n\n   0   \n"
    ), raw=True)

    state_items = []
    for idx in range(30):
        if idx % 5 == 0:
            state_items.append(([0, 1, 3, 2], 1, 137))
        elif idx % 5 == 1:
            state_items.append(([0] * 81, 5000, 2))
        elif idx % 5 == 2:
            state_items.append((make_dense_map(rng, 80), 4095, 9999))
        elif idx % 5 == 3:
            state_items.append(([1, 0], 1 if idx % 2 == 0 else 2, 10000))
        else:
            state_items.append(([2, 3, 0, 3], 20 + idx, 9999))
    suite.add("11_state", "alternating_reset", format_block(state_items))

    numeric_items = [
        (saw_80, 1, 2),
        (saw_80, 2, 10000),
        (saw_80, 3, 9999),
        (saw_80, 4, 9997),
        (saw_80, 5000, 10000),
        (saw_80, 5000, 9999),
        (make_dense_map(rng, 80), 4999, 10000),
        (make_dense_map(rng, 80), 4999, 9999),
        (make_dense_map(rng, 80), 4999, 2),
        ([0, 0, 2, 4, 6, 7, 7, 0], 1, 2),
        ([0, 0, 2, 4, 6, 7, 7, 0], 1, 3),
        ([0, 2, 4, 6, 8, 8, 6, 4, 0], 1, 7),
    ]
    suite.add("12_numeric", "mod_and_accum", format_block(numeric_items))

    long_run_base = [make_max_non_inf_case(rng, idx, 4999, 9999) for idx in range(5)]
    long_run_items = [long_run_base[idx % 5] for idx in range(95)]
    suite.add("13_long_run", "repeated_m80", format_block(long_run_items))

    extreme_items = [
        (make_dense_map(rng, 80), 4095, 9999),
        (make_dense_map(rng, 80), 4095, 10000),
        (make_dense_map(rng, 80), 4991, 9999),
        (make_dense_map(rng, 80), 4991, 10000),
        (make_dense_map(rng, 80), 5000, 9999),
        (make_dense_map(rng, 80), 5000, 10000),
        (saw_80, 4095, 9999),
        (saw_80, 5000, 10000),
        ([80 - i for i in range(81)], 4999, 10000),
        ([80 - i for i in range(81)], 5000, 10000),
        (list(range(81)), 5000, 10000),
        ([0, 0] + [80 if i % 2 == 0 else 0 for i in range(79)], 4095, 9999),
    ]
    suite.add("14_extreme", "combined_maxima", format_block(extreme_items))

    envelope_text = (
        "\r\n002\r\n002\t000 002 \r\n\t002  0010\r\n\r\n\r\n"
        "0003\r\n00 01 03 02\t\r\n01 0137 \r\n\r\n"
        "080\r\n" + "\t".join(f"{v:03d}" for v in saw_80) + "\r\n05000\t09997 \r\n\r\n00"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", envelope_text, expected="4\nInfinity\n256\n", raw=True)
    assert oracle(envelope_text) == "4\nInfinity\n256\n"

    suite.skip("16_recursion", "The solver uses iterative matrix squaring and iterative functional lifting with zero recursion.")

    suite.add("17_memory", "full_pool_m80", format_block([
        (make_dense_map(rng, 80), 5000, 10000),
        (saw_80, 4095, 9999),
        (list(range(80, -1, -1)), 5000, 10000),
    ]))

    suite.skip("18_precision", "All calculations are exact integer modular arithmetic with no floating-point operations.")
    suite.skip("19_collision", "The algorithm uses direct array indexing by interval and ray id with no hash tables.")

    trap_items = [
        ([1, 0], 1, 100),
        ([1, 0], 2, 100),
        ([1, 0], 3, 100),
        ([2, 1, 0], 1, 100),
        ([2, 1, 0], 2, 100),
        ([3, 2, 1, 0], 1, 100),
        ([3, 2, 1, 0], 2, 100),
        ([1, 2, 3, 1, 0], 1, 100),
        ([1, 2, 3, 1, 0], 3, 100),
        ([1, 2, 3, 1, 0], 6, 100),
        ([0, 0, 2, 4, 0], 1, 100),
        ([0, 0, 2, 4, 4], 1, 100),
        ([0, 0, 2, 4, 2, 0], 1, 100),
        ([1, 1, 2, 2, 1], 3, 100),
        ([2, 2, 2, 0], 2, 100),
    ]
    suite.add("20_heuristic_trap", "parity_and_double_rays", format_block(trap_items))

    suite.write()


if __name__ == "__main__":
    build_suite()
