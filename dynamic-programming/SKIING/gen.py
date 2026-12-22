#!/usr/bin/env python3
from fractions import Fraction
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite


def build_gauss_legendre(order):
    half = (order + 1) // 2
    nodes = [0.0] * order
    weights = [0.0] * order
    for idx in range(half):
        guess = math.cos(math.pi * (idx + 0.75) / (order + 0.5))
        while True:
            p0 = 0.0
            p1 = 1.0
            for degree in range(1, order + 1):
                p2 = ((2.0 * degree - 1.0) * guess * p1 - (degree - 1.0) * p0) / degree
                p0 = p1
                p1 = p2
            deriv = order * (guess * p1 - p0) / (guess * guess - 1.0)
            step = p1 / deriv
            guess -= step
            if abs(step) <= 1e-15:
                break
        nodes[idx] = -guess
        nodes[order - 1 - idx] = guess
        weight = 2.0 / ((1.0 - guess * guess) * deriv * deriv)
        weights[idx] = weight
        weights[order - 1 - idx] = weight
    return nodes, weights


GL_NODES, GL_WEIGHTS = build_gauss_legendre(160)


def parse_case(text):
    tokens = text.split()
    n = int(tokens[0])
    assert len(tokens) == 1 + 2 * n
    intervals = []
    for idx in range(n):
        a = float(tokens[1 + 2 * idx])
        b = float(tokens[2 + 2 * idx])
        assert 0.0 < a < b < 1000.0
        intervals.append((a, b))
    return n, intervals


def parse_fraction_case(text):
    tokens = text.split()
    n = int(tokens[0])
    intervals = []
    for idx in range(n):
        a = Fraction(tokens[1 + 2 * idx])
        b = Fraction(tokens[2 + 2 * idx])
        intervals.append((a, b))
    return n, intervals


def oracle_gauss_legendre(intervals):
    if len(intervals) <= 1:
        return 1.0
    a0, b0 = intervals[0]
    left = a0
    right = min([b0] + [b for _, b in intervals[1:]])
    if right <= left:
        return 0.0
    points = sorted({left, right} | {a for a, _ in intervals[1:] if left < a < right})
    others = intervals[1:]
    total = 0.0
    for seg in range(len(points) - 1):
        u = points[seg]
        v = points[seg + 1]
        active = [(a, b, b - a) for a, b in others if a <= u and b >= v]
        mid = 0.5 * (u + v)
        half_len = 0.5 * (v - u)
        seg_sum = 0.0
        for node, weight in zip(GL_NODES, GL_WEIGHTS):
            t = mid + half_len * node
            prod = 1.0
            for _, b, span in active:
                prod *= (b - t) / span
                if prod == 0.0:
                    break
            seg_sum += weight * prod
        total += half_len * seg_sum
    return total / (b0 - a0)


def oracle_exact_monomial(intervals):
    if len(intervals) <= 1:
        return Fraction(1)
    a0, b0 = intervals[0]
    left = a0
    right = min([b0] + [b for _, b in intervals[1:]])
    if right <= left:
        return Fraction(0)
    points = sorted({left, right} | {a for a, _ in intervals[1:] if left < a < right})
    others = intervals[1:]
    total = Fraction(0)
    for seg in range(len(points) - 1):
        u = points[seg]
        v = points[seg + 1]
        poly = [Fraction(1)]
        for a, b in others:
            if a <= u and b >= v:
                span = b - a
                const_term = (b - u) / span
                lin_term = -(v - u) / span
                next_poly = [Fraction(0)] * (len(poly) + 1)
                for deg, coeff in enumerate(poly):
                    next_poly[deg] += coeff * const_term
                    next_poly[deg + 1] += coeff * lin_term
                poly = next_poly
        seg_int = Fraction(0)
        for deg, coeff in enumerate(poly):
            seg_int += coeff / (deg + 1)
        total += (v - u) * seg_int
    return total / (b0 - a0)


def oracle(text):
    n, intervals = parse_case(text)
    gl_val = oracle_gauss_legendre(intervals)
    if n <= 16:
        _, frac_intervals = parse_fraction_case(text)
        exact_val = float(oracle_exact_monomial(frac_intervals))
        assert abs(gl_val - exact_val) <= 1e-8, f"GL vs exact mismatch: {gl_val} vs {exact_val}"
    assert 0.0 <= gl_val <= 1.0
    return f"{gl_val:.10f}"


def fmt_case(intervals, decimals=3):
    lines = [str(len(intervals))]
    fmt = f"{{:.{decimals}f}} {{:.{decimals}f}}"
    for a, b in intervals:
        lines.append(fmt.format(a, b))
    return "\n".join(lines) + "\n"


def trace_sample():
    sample2 = (
        "4\n"
        "3.500 17.300\n"
        "12.700 21.200\n"
        "2.900 15.000\n"
        "1.000 20.000\n"
    )
    _, intervals = parse_fraction_case(sample2)
    a0, b0 = intervals[0]
    left = a0
    right = min([b0] + [b for _, b in intervals[1:]])
    points = sorted({left, right} | {a for a, _ in intervals[1:] if left < a < right})
    lines = [f"bounds L={float(left):.3f} R={float(right):.3f} span0={float(b0 - a0):.3f}"]
    total = Fraction(0)
    for seg in range(len(points) - 1):
        u, v = points[seg], points[seg + 1]
        active = [idx for idx in range(1, len(intervals)) if intervals[idx][0] <= u and intervals[idx][1] >= v]
        b_coeffs = [Fraction(1)] + [Fraction(0)] * len(active)
        m = 0
        for idx in active:
            ai, bi = intervals[idx]
            p = (bi - u) / (bi - ai)
            q = (bi - v) / (bi - ai)
            m += 1
            for k in range(m, 0, -1):
                b_coeffs[k] = ((m - k) * p * b_coeffs[k] + k * q * b_coeffs[k - 1]) / m
            b_coeffs[0] = p * b_coeffs[0]
        seg_int = (v - u) * sum(b_coeffs) / (m + 1)
        total += seg_int
        lines.append(
            f"seg [{float(u):.3f}, {float(v):.3f}] active={active} deg={m} "
            f"part={float(seg_int / (b0 - a0)):.6f}"
        )
    ans = total / (b0 - a0)
    lines.append(f"total={float(ans):.10f}")
    return "\n".join(lines)


def make_random_case(rng, seed_index):
    mode = seed_index % 4
    if mode == 0:
        n = rng.randint(2, 30)
        lo, hi = 1.0, 100.0
    elif mode == 1:
        n = rng.randint(30, 150)
        lo, hi = 0.01, 999.0
    elif mode == 2:
        n = rng.randint(150, 300)
        lo, hi = 100.0, 900.0
    else:
        n = 300
        lo, hi = 0.001, 999.999

    intervals = []
    a0 = round(rng.uniform(lo, hi - 5.0), 3)
    b0 = round(rng.uniform(a0 + 0.05, min(hi, a0 + 400.0)), 3)
    intervals.append((a0, b0))
    for _ in range(n - 1):
        style = rng.random()
        if style < 0.6:
            a = round(rng.uniform(max(0.001, a0 - 50.0), b0), 3)
            b = round(rng.uniform(max(a + 0.001, a0 + 0.01), min(999.999, b0 + 200.0)), 3)
        else:
            a = round(rng.uniform(lo, hi - 0.1), 3)
            b = round(rng.uniform(a + 0.001, hi), 3)
        if b <= a:
            b = round(a + 0.001, 3)
        if b >= 1000.0:
            a = round(999.997, 3)
            b = round(999.999, 3)
        intervals.append((a, b))
    return fmt_case(intervals, 3)


def build_suite():
    suite = Suite(
        "SKIING",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=4804,
        max_output_bytes=13,
    )

    sample1 = (
        "2\n"
        "1.000 5.000\n"
        "2.500 3.000\n"
    )
    sample2 = (
        "4\n"
        "3.500 17.300\n"
        "12.700 21.200\n"
        "2.900 15.000\n"
        "1.000 20.000\n"
    )
    suite.sample(sample1)
    suite.add("01_sample", "sample2", sample2)

    suite.add("02_tiny", "n1_solo", fmt_case([(10.0, 20.0)]))
    suite.add("02_tiny", "n2_disjoint_win", fmt_case([(1.0, 2.0), (3.0, 4.0)]))
    suite.add("02_tiny", "n2_disjoint_lose", fmt_case([(3.0, 4.0), (1.0, 2.0)]))
    suite.add("02_tiny", "n2_touching_win", fmt_case([(1.0, 2.0), (2.0, 3.0)]))
    suite.add("02_tiny", "n2_touching_lose", fmt_case([(2.0, 3.0), (1.0, 2.0)]))
    suite.add("02_tiny", "n2_equal", fmt_case([(1.0, 5.0), (1.0, 5.0)]))

    suite.add("03_boundary", "min_max_domain", fmt_case([(0.001, 999.999), (0.001, 999.999)]))
    suite.add("03_boundary", "upper_edge", fmt_case([(999.997, 999.999), (999.998, 999.999)]))
    suite.add("03_boundary", "lower_edge", fmt_case([(0.001, 0.003), (0.002, 0.004)]))
    suite.add("03_boundary", "n300_equal_cut", fmt_case([(1.0, 10.0)] + [(10.0, 20.0)] * 299))
    suite.add("03_boundary", "n300_blocked_early", fmt_case([(5.0, 10.0), (1.0, 5.0)] + [(2.0, 20.0)] * 298))
    suite.add("03_boundary", "n299_stair", fmt_case([(1.0, 500.0)] + [(2.0 + i, 501.0 + i) for i in range(298)]))

    suite.add("04_structured", "all_equal_n10", fmt_case([(10.0, 20.0)] * 10))
    suite.add("04_structured", "all_equal_n300", fmt_case([(100.0, 200.0)] * 300))
    suite.add("04_structured", "sorted_asc", fmt_case([(1.0, 400.0)] + [(1.0 + i, 400.0 + i) for i in range(1, 50)]))
    suite.add("04_structured", "sorted_desc", fmt_case([(1.0, 400.0)] + [(400.0 - i, 800.0 - i) for i in range(1, 50)]))
    suite.add("04_structured", "concentric", fmt_case([(1.0, 100.0)] + [(1.0 + i, 100.0 - i) for i in range(1, 40)]))
    suite.add("04_structured", "duplicates_mixed", fmt_case([(2.0, 10.0)] + [(3.0, 8.0)] * 20 + [(1.0, 9.0)] * 20))

    adv_stagger = [(1.0, 900.0)] + [(1.0 + i * 2.0, 900.0 + i * 0.1) for i in range(1, 300)]
    suite.add("05_adversarial", "n300_all_enter_inside", fmt_case(adv_stagger))
    adv_dense = [(10.0, 20.0)] + [(10.0 + i * 0.03, 20.0 + i * 0.001) for i in range(1, 300)]
    suite.add("05_adversarial", "n300_tight_stagger", fmt_case(adv_dense))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", make_random_case(rng, seed), seed=seed)

    ex_idx = 0
    for a1 in (1, 2, 3):
        for b1 in range(a1 + 1, 5):
            suite.add("07_exhaustive", f"pair_{ex_idx:02d}", fmt_case([(1.0, 3.0), (float(a1), float(b1))], 1))
            ex_idx += 1

    max_in_intervals = [(100.001, 999.999)]
    for i in range(1, 300):
        max_in_intervals.append((100.001 + i * 2.0, 999.999))
    suite.add("08_max_input", "n300_full_width", fmt_case(max_in_intervals, 3))

    suite.add("09_max_output", "fixed10", fmt_case([(1.0, 9.0), (2.0, 8.0), (3.0, 7.0)], 3))

    fmt_text = "\n\n  4  \n\t3.500\t\t17.300  \n\n12.700   21.200\n  2.900\t15.000  \n1.000 20.000\n\n"
    suite.add("10_format", "spaces_tabs_blanks", fmt_text, raw=True)

    suite.add("11_state", "contrast_zero", fmt_case([(5.0, 6.0), (1.0, 2.0)]))
    suite.add("11_state", "contrast_one", fmt_case([(1.0, 2.0), (2.0, 5.0)]))

    suite.add("12_numeric", "very_thin_both", "2\n10.0000000 10.0000010\n10.0000005 10.0000015\n")
    suite.add("12_numeric", "wide_vs_thin", "2\n0.001 999.999\n500.000 500.001\n")
    suite.add("12_numeric", "near_zero_prob", fmt_case([(1.0, 100.0)] + [(0.999, 1.001)] * 20))
    suite.add("12_numeric", "near_one_prob", fmt_case([(1.0, 100.0)] + [(99.998, 99.999)]))

    long_intervals = [(0.5, 999.5)] + [(1.0 + i * 3.0, 999.6) for i in range(299)]
    suite.add("13_long_run", "n300_max_intervals", fmt_case(long_intervals, 3))

    extreme_intervals = [(0.001, 999.999)] + [(0.002 + i * 3.0, 999.998) for i in range(299)]
    suite.add("14_extreme", "combined_max", fmt_case(extreme_intervals, 3))

    env_text = "3\r\n003.500\t017.300   \r\n012.700\t021.200\r\n002.900   015.000"
    suite.add("15_envelope", "crlf_zeros_tabs_eof", env_text, raw=True)

    suite.skip(
        "16_recursion",
        "The solver uses only flat iterative loops over intervals and Bernstein terms with no recursion.",
    )

    mem_intervals = [(1.0, 900.0)] + [(1.0 + i * 2.5, 950.0) for i in range(299)]
    suite.add("17_memory", "n300_full_degree", fmt_case(mem_intervals, 3))

    prec_equal = fmt_case([(1.0, 2.0)] * 300, 3)
    suite.add("18_precision", "exact_one_over_300", prec_equal)
    prec_chain = fmt_case([(1.0, 50.0)] + [(1.0 + i * 0.1, 50.0 + i * 0.1) for i in range(1, 300)], 3)
    suite.add("18_precision", "degree299_chain", prec_chain)
    prec_tiny_gap = "3\n1.000000 10.000000\n1.000001 10.000001\n1.000002 10.000002\n"
    suite.add("18_precision", "micro_gaps", prec_tiny_gap)

    suite.skip(
        "19_collision",
        "No hash table or key-bucketing structure is used because racers live in dense indexed arrays.",
    )

    trap_tail = fmt_case([(1.0, 100.0), (2.0, 2.1)])
    suite.add("20_heuristic_trap", "wide_left_tail_beats_tight", trap_tail)
    trap_indep = fmt_case([(1.0, 10.0), (1.0, 10.0), (1.0, 10.0), (1.0, 10.0)])
    suite.add("20_heuristic_trap", "pairwise_indep_fails", trap_indep)
    trap_mean = fmt_case([(0.5, 20.0), (1.0, 1.5), (1.0, 1.5)])
    suite.add("20_heuristic_trap", "bad_mean_good_start", trap_mean)

    report = suite.write()
    assert abs(float(oracle(sample1)) - 0.437500) <= 1e-6
    assert abs(float(oracle(sample2)) - 0.263541) <= 1e-6
    assert abs(float(oracle(prec_equal)) - (1.0 / 300.0)) <= 1e-10
    assert abs(float(oracle(fmt_case([(1.0, 2.0)] * 10))) - 0.1) <= 1e-10
    return report


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(trace_sample())
    else:
        build_suite()
