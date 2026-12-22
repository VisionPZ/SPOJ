#!/usr/bin/env python3
from pathlib import Path
import math
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, "/home/pingz/Code/SPOJ/skills/spoj/tools")
from spoj_hardcases import Suite


def exact_probability(clear_prob_str, player_count, level_count):
    clear_prob = float(clear_prob_str)
    if clear_prob <= 0.0 or clear_prob >= 1.0:
        return 0.0
    fail_prob = 1.0 - clear_prob
    total_prob = 0.0
    other_players = player_count - 1
    for level_idx in range(1, level_count + 1):
        level_power = math.pow(clear_prob, level_idx)
        if level_power == 0.0:
            break
        total_prob += level_power * fail_prob * math.pow(1.0 - level_power, other_players)
    return float(player_count) * total_prob


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    test_cases = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(test_cases):
        prob_str = tokens[cursor]
        player_count = int(tokens[cursor + 1])
        level_count = int(tokens[cursor + 2])
        cursor += 3
        val = exact_probability(prob_str, player_count, level_count)
        if val < 0.0:
            val = 0.0
        elif val > 1.0:
            val = 1.0
        lines.append(f"{val:.4f}")
    return "\n".join(lines) + "\n"


def format_case(rows):
    return f"{len(rows)}\n" + "\n".join(f"{prob} {players} {levels}" for prob, players, levels in rows) + "\n"


def check_oracle_invariants():
    assert oracle("1\n1.0 4 4\n") == "0.0000\n"
    assert oracle("1\n0.0 5 10\n") == "0.0000\n"
    assert oracle("1\n0.5 1 4\n") == "0.4688\n"
    assert oracle("1\n0.15 2 1\n") == "0.2167\n"
    assert oracle("2\n0.5 3 4\n0.9 3 3\n") == "0.6244\n0.0275\n"


def build_suite():
    check_oracle_invariants()
    max_input_target = 159989
    max_output_target = 69993
    suite = Suite(
        "WINGOLD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    sample_input = (
        "6\n"
        "0.43 3 2\n"
        "0.5 3 4\n"
        "0.2 3 4\n"
        "0.1 4 5\n"
        "0.9 3 3\n"
        "1.0 4 4\n"
    )
    suite.sample(sample_input)

    suite.add("02_tiny", "solo_zero", format_case([("0", 1, 1)]))
    suite.add("02_tiny", "solo_half", format_case([("0.5", 1, 1)]))
    suite.add("02_tiny", "solo_one", format_case([("1", 1, 1)]))
    suite.add("02_tiny", "duo_one_level", format_case([("0.5", 2, 1)]))

    suite.add("03_boundary", "prob_zero", format_case([("0.0", 2, 1), ("0.0", 2, 99), ("0.0", 999, 99)]))
    suite.add("03_boundary", "prob_one", format_case([("1.0", 2, 1), ("1.0", 2, 99), ("1.0", 999, 99)]))
    suite.add("03_boundary", "solo_limits", format_case([("0.0", 1, 1), ("0.001", 1, 99), ("0.999", 1, 99), ("1.0", 1, 99)]))
    suite.add("03_boundary", "player_edges", format_case([("0.5", 1, 10), ("0.5", 2, 10), ("0.5", 998, 10), ("0.5", 999, 10)]))
    suite.add("03_boundary", "level_edges", format_case([("0.9", 50, 1), ("0.9", 50, 2), ("0.9", 50, 98), ("0.9", 50, 99)]))

    suite.add("04_structured", "prob_asc", format_case([(f"{i / 100:.2f}", 5, 10) for i in range(101)]))
    suite.add("04_structured", "prob_desc", format_case([(f"{i / 100:.2f}", 10, 20) for i in range(100, -1, -1)]))
    suite.add("04_structured", "alternating_edges", format_case([("0.0" if i % 2 == 0 else "1.0", 2 + (i % 5), 1 + (i % 10)) for i in range(60)]))

    suite.add("05_adversarial", "high_p_max_nm", format_case([(f"{0.90 + i * 0.001:.3f}", 999, 99) for i in range(100)]))
    suite.add("05_adversarial", "peak_zone_999", format_case([(f"{0.85 + i * 0.002:.3f}", 999, 99) for i in range(75)]))
    suite.add("05_adversarial", "mid_p_max_nm", format_case([(f"{0.1 + i * 0.01:.2f}", 999, 99) for i in range(85)]))

    def make_random_block(rng, per_seed):
        count = per_seed if rng.random() > 0.2 else 200
        rows = []
        for _ in range(count):
            mode = rng.randrange(5)
            if mode == 0:
                prob = f"{rng.random():.6f}"
                players = rng.randint(1, 999)
                levels = rng.randint(1, 99)
            elif mode == 1:
                prob = f"{0.85 + rng.random() * 0.1499:.6f}"
                players = rng.randint(100, 999)
                levels = rng.randint(30, 99)
            elif mode == 2:
                prob = f"{rng.random() * 0.05:.6f}"
                players = rng.randint(2, 50)
                levels = rng.randint(1, 20)
            elif mode == 3:
                prob = f"{rng.random():.3f}"
                players = rng.randint(2, 15)
                levels = rng.randint(1, 15)
            else:
                prob = rng.choice(["0", "0.0", "1", "1.0", "0.5"])
                players = rng.randint(1, 999)
                levels = rng.randint(1, 99)
            rows.append((prob, players, levels))
        return format_case(rows)

    suite.random_cases(make_random_block, seeds=32, per_seed=80)

    small_grid_one = []
    for players in range(1, 5):
        for levels in range(1, 5):
            for prob in ("0.0", "0.25", "0.5", "0.75", "1.0"):
                small_grid_one.append((prob, players, levels))
    suite.add("07_exhaustive", "grid_quarters", format_case(small_grid_one))

    small_grid_two = []
    for players in (2, 3, 5, 10):
        for levels in (1, 2, 3, 5, 8):
            for prob in ("0.1", "0.3", "0.6", "0.8", "0.9"):
                small_grid_two.append((prob, players, levels))
    suite.add("07_exhaustive", "grid_tenths", format_case(small_grid_two))

    max_in_rows = [(f"{0.100000 + (i % 899999) / 1000000:.6f}", 999, 99) for i in range(9999)]
    suite.add("08_max_input", "max_9999_full_width", format_case(max_in_rows))

    max_out_rows = [(f"{0.50 + (i % 49) * 0.01:.2f}", 2 + (i % 998), 1 + (i % 99)) for i in range(9999)]
    suite.add("09_max_output", "max_9999_lines", format_case(max_out_rows))

    suite.add("10_format", "blank_lines_spaces", "3\n\n  0.43   3    2  \n\n0.5   3\t4\n   0.9    3   3\n\n")
    suite.add("10_format", "indented_multi", "  2  \n   0.2   3   4   \n   1.0   4   4   \n")

    suite.add("11_state", "mixed_cycle", format_case([
        ("0.0", 1, 1),
        ("0.99", 999, 99),
        ("1.0", 500, 50),
        ("0.0", 500, 50),
        ("0.5", 1, 99),
        ("0.43", 3, 2),
        ("0.0001", 2, 1),
        ("0.9999", 999, 99),
    ] * 8))
    suite.add("11_state", "solo_then_large", format_case([
        ("0.2", 1, 5),
        ("0.95", 999, 99),
        ("0.7", 1, 99),
        ("0.1", 4, 5),
    ] * 10))

    suite.add("12_numeric", "tiny_probs", format_case([
        ("0.000001", 2, 1),
        ("0.000001", 999, 99),
        ("1e-6", 2, 5),
        ("1e-9", 500, 99),
        ("1e-12", 999, 99),
        ("5e-2", 4, 10),
    ]))
    suite.add("12_numeric", "near_one_probs", format_case([
        ("0.9999", 2, 1),
        ("0.9999", 999, 99),
        ("0.999999", 2, 99),
        ("0.999999", 999, 99),
        ("0.999999999", 999, 99),
        ("0.999999999999", 10, 99),
    ]))

    long_run_rows = [(f"{0.80 + (i % 199) * 0.001:.3f}", 999, 99) for i in range(9999)]
    suite.add("13_long_run", "worst_9999_m99_n999", format_case(long_run_rows))

    extreme_rows = [(f"{0.900000 + (i % 99000) / 1000000:.6f}", 999, 99) for i in range(9999)]
    suite.add("14_extreme", "combined_maxima", format_case(extreme_rows))

    env_text_crlf = "4\r\n00.43\t003\t002  \r\n.5  3  4\r\n001.0  4  4\r\n0.2000 3 4"
    suite.add("15_envelope", "crlf_tabs_leading_zeros_eof", env_text_crlf, expected=oracle(env_text_crlf), raw=True)
    env_text_eof = "3\n+0.5 03 04\n0. 2 2\n00.9 003 003"
    suite.add("15_envelope", "plus_trailing_dot_no_nl", env_text_eof, expected=oracle(env_text_eof), raw=True)

    suite.skip("16_recursion", "direct iterative summation over m < 100 levels uses no recursion or graph traversal")
    suite.skip("17_memory", "constraints T < 10000, n < 1000, m < 100 require only O(1) working memory per test case")

    suite.add("18_precision", "long_chains_m99", format_case([
        (f"{0.90 + i * 0.0005:.4f}", 100 + i * 10, 99) for i in range(80)
    ]))
    suite.add("18_precision", "binary_midpoint_printf", format_case([
        (f"0.{i}5", 2, 1) for i in range(10)
    ]))
    suite.add("18_precision", "high_digit_inputs", format_case([
        ("0.3333333333333333", 3, 20),
        ("0.6666666666666667", 10, 50),
        ("0.9123456789012345", 25, 99),
        ("0.1415926535897932", 7, 15),
        ("0.9876543210987654", 999, 99),
        ("0.9500000000000001", 40, 99),
    ]))

    suite.skip("19_collision", "no hash tables, maps, or keys are used because each test case evaluates independently")

    suite.add("20_heuristic_trap", "geom_vs_truncated_top", format_case([
        ("0.9", 2, 1),
        ("0.95", 3, 3),
        ("0.8", 4, 2),
        ("0.7", 5, 1),
        ("0.6", 2, 2),
    ]))
    suite.add("20_heuristic_trap", "solo_vs_pair", format_case([
        ("0.0", 1, 1),
        ("0.0", 2, 1),
        ("0.5", 1, 4),
        ("0.5", 2, 4),
        ("1.0", 1, 4),
        ("1.0", 2, 4),
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
