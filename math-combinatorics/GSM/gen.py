#!/usr/bin/env python3
from fractions import Fraction
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SCALE_INT = 100_000_000_000
SCALE_FLOAT = 100_000_000_000.0
MAX_INPUT_BYTES = 250_000
MAX_OUTPUT_BYTES = 840_000


def first_to_fraction(target, prob):
    other = 1 - prob
    dp = {(0, 0): Fraction(1)}
    win = Fraction(0)
    for _ in range(2 * (target - 1)):
        nxt = {}
        for (a, b), mass in dp.items():
            if a == target:
                win += mass
            elif b == target:
                continue
            else:
                nxt[(a + 1, b)] = nxt.get((a + 1, b), Fraction(0)) + mass * prob
                nxt[(a, b + 1)] = nxt.get((a, b + 1), Fraction(0)) + mass * other
        dp = nxt
    deuce = Fraction(0)
    for (a, b), mass in dp.items():
        if a == target:
            win += mass
        elif b == target:
            continue
        elif a == target - 1 and b == target - 1:
            deuce += mass
        else:
            raise AssertionError(f"unexpected unfinished state {(a, b)}")
    return win + deuce * (prob * prob) / (prob * prob + other * other)


def set_fraction(game_win, tie_win):
    game_lose = 1 - game_win
    dp = {(0, 0): Fraction(1)}
    win = Fraction(0)
    for _ in range(10):
        nxt = {}
        for (a, b), mass in dp.items():
            if a == 6:
                win += mass
            elif b == 6:
                continue
            else:
                nxt[(a + 1, b)] = nxt.get((a + 1, b), Fraction(0)) + mass * game_win
                nxt[(a, b + 1)] = nxt.get((a, b + 1), Fraction(0)) + mass * game_lose
        dp = nxt
    five_all = Fraction(0)
    for (a, b), mass in dp.items():
        if a == 6:
            win += mass
        elif b == 6:
            continue
        elif a == 5 and b == 5:
            five_all += mass
        else:
            raise AssertionError(f"unexpected set state {(a, b)}")
    win += five_all * (game_win * game_win + 2 * game_win * game_lose * tie_win)
    return win


def exact_oracle_values(prob_str):
    prob = Fraction(prob_str)
    assert 0 <= prob <= 1
    game_win = first_to_fraction(4, prob)
    tie_win = first_to_fraction(7, prob)
    set_win = set_fraction(game_win, tie_win)
    match_win = set_win * set_win + 2 * set_win * set_win * (1 - set_win)
    return game_win, set_win, match_win


def round_half_even_scaled(value):
    scaled = value * SCALE_FLOAT
    whole = int(scaled)
    rem = scaled - whole
    if rem > 0.5 or (rem == 0.5 and (whole & 1) != 0):
        whole += 1
    if whole >= SCALE_INT:
        return SCALE_INT
    if whole <= 0:
        return 0
    return whole


def format_scaled(scaled):
    if scaled >= SCALE_INT:
        return "1.00000000000"
    if scaled <= 0:
        return "0.00000000000"
    return f"0.{scaled:011d}"


def fast_probs(prob_str):
    prob = float(prob_str)
    flip = prob > 0.5
    lo = 1.0 - prob if flip else prob
    hi = 1.0 - lo
    p2 = lo * lo
    q2 = hi * hi
    p4 = p2 * p2
    denom = p2 + q2
    game_lo = p4 * (1.0 + hi * (4.0 + 10.0 * hi)) + 20.0 * (p4 * lo) * (q2 * hi) / denom
    p6 = p4 * p2
    q6 = q2 * q2 * q2
    tie_lo = (
        p6 * lo * (1.0 + hi * (7.0 + hi * (28.0 + hi * (84.0 + hi * (210.0 + 462.0 * hi)))))
        + 924.0 * p6 * q6 * p2 / denom
    )
    h = 1.0 - game_lo
    g2 = game_lo * game_lo
    g5 = g2 * g2 * game_lo
    g6 = g5 * game_lo
    h2 = h * h
    h5 = h2 * h2 * h
    set_lo = (
        g6 * (1.0 + h * (6.0 + h * (21.0 + h * (56.0 + 126.0 * h))))
        + 252.0 * g5 * h5 * (g2 + 2.0 * game_lo * h * tie_lo)
    )
    match_lo = set_lo * set_lo * (3.0 - 2.0 * set_lo)
    g_s = round_half_even_scaled(game_lo)
    s_s = round_half_even_scaled(set_lo)
    m_s = round_half_even_scaled(match_lo)
    if flip:
        g_s = SCALE_INT - g_s
        s_s = SCALE_INT - s_s
        m_s = SCALE_INT - m_s
    return g_s, s_s, m_s


def verify_against_fraction(prob_strs):
    for raw in prob_strs:
        exact_g, exact_s, exact_m = exact_oracle_values(raw)
        fast_g, fast_s, fast_m = fast_probs(raw)
        for label, exact_v, fast_s_val in (
            ("game", exact_g, fast_g),
            ("set", exact_s, fast_s),
            ("match", exact_m, fast_m),
        ):
            diff = abs(float(exact_v) - fast_s_val / SCALE_FLOAT)
            assert diff <= 1e-11, f"{raw} {label}: diff={diff}"
            exact_scaled = round(exact_v * SCALE_INT)
            assert exact_scaled == fast_s_val, f"{raw} {label}: {exact_scaled} != {fast_s_val}"


def format_block(values):
    return "\n".join(values + ["-1"]) + "\n"


def oracle(text):
    out_lines = []
    for tok in text.split():
        val = float(tok)
        if val < 0.0:
            break
        g_s, s_s, m_s = fast_probs(tok)
        out_lines.append(f"{format_scaled(g_s)} {format_scaled(s_s)} {format_scaled(m_s)}")
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def build_suite():
    suite = Suite(
        "GSM",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = "0.5\n0.3\n0.7\n-1\n"
    sample_expected = (
        "0.50000000000 0.50000000000 0.50000000000\n"
        "0.09921103448 0.00016770463 0.00000008437\n"
        "0.90078896552 0.99983229537 0.99999991563\n"
    )
    verify_against_fraction(["0.5", "0.3", "0.7", "0", "1", "0.0", "1.0"])
    suite.add("01_sample", "sample", sample_text, expected=sample_expected)

    suite.add("02_tiny", "empty_sentinel", "-1\n")
    suite.add("02_tiny", "single_zero", format_block(["0"]))
    suite.add("02_tiny", "single_one", format_block(["1"]))
    suite.add("02_tiny", "single_half", format_block(["0.5"]))

    boundary_vals = [
        "0",
        "0.0",
        "0.00000000001",
        "0.000001",
        "0.0001",
        "0.001",
        "0.01",
        "0.1",
        "0.25",
        "0.4",
        "0.49",
        "0.499",
        "0.499999",
        "0.4999999999",
        "0.5",
        "0.5000000001",
        "0.500001",
        "0.501",
        "0.51",
        "0.6",
        "0.75",
        "0.9",
        "0.99",
        "0.999",
        "0.9999",
        "0.999999",
        "0.99999999999",
        "1.0",
        "1",
    ]
    verify_against_fraction(boundary_vals)
    suite.add("03_boundary", "extremes", format_block(boundary_vals))
    suite.add("03_boundary", "near_half_grid", format_block([f"{0.49 + i * 0.0002:.4f}" for i in range(101)]))
    suite.add("03_boundary", "near_zero_and_one", format_block(
        [f"1e-{k}" for k in range(1, 20)] + [f"0.{'9' * k}" for k in range(1, 16)]
    ))

    suite.add("04_structured", "ascending", format_block([f"{i / 200:.4f}" for i in range(201)]))
    suite.add("04_structured", "descending", format_block([f"{i / 200:.4f}" for i in range(200, -1, -1)]))
    suite.add("04_structured", "all_half", format_block(["0.5"] * 100))
    suite.add("04_structured", "all_three_tenths", format_block(["0.3"] * 100))
    suite.add("04_structured", "alternating_extremes", format_block(["0", "1"] * 100))
    suite.add("04_structured", "symmetric_pairs", format_block(
        [item for i in range(1, 100) for item in (f"{i / 200:.4f}", f"{(200 - i) / 200:.4f}")]
    ))

    steep_vals = [f"{0.45 + i * 0.0005:.6f}" for i in range(201)]
    suite.add("05_adversarial", "steep_transition", format_block(steep_vals))
    suite.add("05_adversarial", "symmetry_stress", format_block(
        [item for i in range(1, 150) for item in (f"{0.5 - i * 0.003:.6f}", f"{0.5 + i * 0.003:.6f}")]
    ))
    suite.add("05_adversarial", "tiny_and_almost_one", format_block(
        [f"{i * 1e-6:.9f}" for i in range(1, 101)]
        + [f"{1.0 - i * 1e-6:.9f}" for i in range(1, 101)]
    ))

    def make_random_block(rng, per_seed):
        lines = []
        for idx in range(per_seed):
            mode = idx % 5
            if mode == 0:
                val = rng.random()
                lines.append(f"{val:.6f}")
            elif mode == 1:
                val = 0.4 + 0.2 * rng.random()
                lines.append(f"{val:.8f}")
            elif mode == 2:
                val = rng.random() ** 3
                lines.append(f"{val:.10f}")
            elif mode == 3:
                val = 1.0 - (rng.random() ** 3)
                lines.append(f"{val:.10f}")
            else:
                val = rng.randint(0, 10000) / 10000.0
                lines.append(f"{val:.4f}")
        if rng.random() < 0.15:
            verify_against_fraction(lines[:5])
        return format_block(lines)

    suite.random_cases(make_random_block, seeds=32, per_seed=60)

    suite.add("07_exhaustive", "hundredths", format_block([f"{i / 100:.2f}" for i in range(101)]))
    suite.add("07_exhaustive", "thousandths", format_block([f"{i / 1000:.3f}" for i in range(1001)]))
    suite.add("07_exhaustive", "dyadic_256", format_block([f"{i / 256:.12f}" for i in range(257)]))
    verify_against_fraction([f"{i / 64:.6f}" for i in range(65)])
    suite.add("07_exhaustive", "dyadic_64", format_block([f"{i / 64:.6f}" for i in range(65)]))

    max_count = 20000
    max_in_vals = [f"{(i % 19999) / 19999.0:.10f}" for i in range(max_count)]
    suite.add("08_max_input", "twenty_thousand_long", format_block(max_in_vals))

    max_out_vals = [f"{((i * 17) % 10001) / 10000.0:.6f}" for i in range(max_count)]
    suite.add("09_max_output", "twenty_thousand_out", format_block(max_out_vals))

    fmt_text = (
        "\n"
        "  0.5  \n"
        "\t0.3\t\n"
        "\n\n"
        "000.70000\n"
        "  00.0000 \n"
        "1.0000000\n"
        "+0.25\n"
        ".5\n"
        "1.\n"
        "  -1.0  \n"
    )
    suite.add("10_format", "whitespace_and_forms", fmt_text)

    state_vals = ["0", "1", "0.3", "0.7", "0.5", "0.001", "0.999", "0.49", "0.51"] * 40
    suite.add("11_state", "repeated_cycles", format_block(state_vals))
    suite.add("11_state", "trailing_after_sentinel", "0.2\n0.8\n-1\n0.9\n0.1\n")

    numeric_vals = [
        "0.000000000000000000",
        "1.000000000000000000",
        "0.000000000000000001",
        "0.999999999999999999",
        "0.123456789012345678",
        "0.876543210987654322",
        "0.00000001",
        "0.99999999",
        "0.500000000000000000",
        "1e-1",
        "5e-1",
        "2.5e-1",
        "1.0E+0",
        "7.5E-2",
        "3e-15",
        "9e-30",
        "1e-35",
        "1e-45",
        "0.0000000000000000000000000000000000000000001",
        "0.500000000000000000000000",
    ]
    suite.add("12_numeric", "high_digits_and_sci", format_block(numeric_vals))

    long_run_vals = [f"{((i * 37 + 13) % 20001) / 20000.0:.8f}" for i in range(max_count)]
    suite.add("13_long_run", "twenty_thousand_mixed", format_block(long_run_vals))

    extreme_pool = [
        "0.0000000000",
        "1.0000000000",
        "0.5000000000",
        "0.4999999999",
        "0.5000000001",
        "0.0000000001",
        "0.9999999999",
        "0.3000000000",
        "0.7000000000",
        "0.0100000000",
    ]
    extreme_vals = [extreme_pool[i % len(extreme_pool)] for i in range(max_count)]
    suite.add("14_extreme", "twenty_thousand_extremes", format_block(extreme_vals))

    crlf_text = "0.5\r\n  0.3\r\n\t0.7\t\r\n00.2500\r\n1.000\r\n-1\r\n"
    suite.add("15_envelope", "crlf_tabs_zeros", crlf_text, raw=True, expected=oracle(crlf_text))
    no_nl_text = "0.2\n0.5\n0.8\n-1"
    suite.add("15_envelope", "no_trailing_newline", no_nl_text, raw=True, expected=oracle(no_nl_text))
    garbage_text = "  00.4\t\n\r\n0.60000\n-1\n0.1\n0.9\n"
    suite.add("15_envelope", "sentinel_stops_parsing", garbage_text, raw=True, expected=oracle(garbage_text))

    precision_vals = [
        "0.2",
        "0.3",
        "0.35",
        "0.4",
        "0.42",
        "0.45",
        "0.47",
        "0.48",
        "0.495",
        "0.4995",
        "0.49995",
        "0.499995",
        "0.500005",
        "0.50005",
        "0.5005",
        "0.505",
        "0.52",
        "0.55",
        "0.6",
        "0.65",
        "0.7",
        "0.8",
        "0.15",
        "0.85",
        "0.05",
        "0.95",
        "0.0125",
        "0.9875",
        "0.333333",
        "0.666667",
        "0.142857",
        "0.857143",
    ]
    verify_against_fraction(precision_vals)
    suite.add("18_precision", "verified_rationals", format_block(precision_vals))
    suite.add("18_precision", "fine_near_half", format_block([f"{0.499 + i * 0.00001:.7f}" for i in range(201)]))

    suite.skip(
        "16_recursion",
        "closed-form polynomial formulas compute game, set, and match probabilities directly with no recursion",
    )
    suite.skip(
        "17_memory",
        "each test case is independent and evaluated in constant memory with no dynamic data structures",
    )
    suite.skip(
        "19_collision",
        "pure arithmetic evaluation uses no hash tables, sets, maps, or key indexing",
    )
    suite.skip(
        "20_heuristic_trap",
        "exact closed-form probability evaluation involves no search, greedy choices, or heuristics",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
