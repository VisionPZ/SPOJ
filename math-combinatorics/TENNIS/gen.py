#!/usr/bin/env python3
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 6 + 10000 * 6
MAX_OUTPUT_BYTES = 9 * 19 + 90 * 20 + 900 * 21 + 9000 * 22 + 23

GAME_CACHE = {}
PAIR_CACHE = {}


def game_win_dp(point_percent):
    if point_percent in GAME_CACHE:
        return GAME_CACHE[point_percent]
    win_p = Fraction(point_percent, 100)
    lose_p = Fraction(100 - point_percent, 100)
    dp = [[Fraction(0)] * 5 for _ in range(5)]
    dp[0][0] = Fraction(1)
    win_total = Fraction(0)
    for total in range(7):
        for own in range(min(4, total + 1)):
            opp = total - own
            if opp > 3:
                continue
            prob = dp[own][opp]
            if not prob:
                continue
            if own == 3 and opp == 3:
                continue
            if own == 3:
                win_total += prob * win_p
            else:
                dp[own + 1][opp] += prob * win_p
            dp[own][opp + 1] += prob * lose_p
    deuce_win = (win_p * win_p) / (win_p * win_p + lose_p * lose_p)
    result = win_total + dp[3][3] * deuce_win
    GAME_CACHE[point_percent] = result
    return result


def set_win_dp(first_game_prob, second_game_prob):
    dp = [[Fraction(0)] * 7 for _ in range(7)]
    dp[0][0] = Fraction(1)
    for total in range(11):
        for own in range(min(6, total + 1)):
            opp = total - own
            if opp > 5:
                continue
            if own == 5 and opp == 5:
                continue
            prob = dp[own][opp]
            if not prob:
                continue
            game_prob = first_game_prob if total % 2 == 0 else second_game_prob
            dp[own + 1][opp] += prob * game_prob
            dp[own][opp + 1] += prob * (1 - game_prob)
    win_before = sum(dp[6][opp] for opp in range(5))
    both_win = first_game_prob * second_game_prob
    both_lose = (1 - first_game_prob) * (1 - second_game_prob)
    deuce_win = both_win / (both_win + both_lose)
    return win_before + dp[5][5] * deuce_win


def format_exact_percent(fraction_value):
    scaled = fraction_value * 100 * 10000
    quotient, remainder = divmod(scaled.numerator, scaled.denominator)
    twice_rem = 2 * remainder
    if twice_rem > scaled.denominator:
        quotient += 1
    elif twice_rem == scaled.denominator and (quotient & 1):
        quotient += 1
    return f"{quotient // 10000}.{quotient % 10000:04d}%"


def match_percent_text(serve_percent, receive_percent):
    key = (serve_percent, receive_percent)
    if key in PAIR_CACHE:
        return PAIR_CACHE[key]
    serve_game = game_win_dp(serve_percent)
    receive_game = game_win_dp(receive_percent)
    maryanna_first = set_win_dp(serve_game, receive_game)
    lucyanna_first = set_win_dp(receive_game, serve_game)
    set_probs = [maryanna_first, lucyanna_first, maryanna_first, lucyanna_first, maryanna_first]
    wins_dp = [Fraction(1), Fraction(0), Fraction(0), Fraction(0)]
    for sp in set_probs:
        next_dp = [Fraction(0), Fraction(0), Fraction(0), Fraction(0)]
        for won in range(3):
            next_dp[won + 1] += wins_dp[won] * sp
            next_dp[won] += wins_dp[won] * (1 - sp)
        next_dp[3] += wins_dp[3]
        wins_dp = next_dp
    text = format_exact_percent(wins_dp[3])
    PAIR_CACHE[key] = text
    return text


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    lines = []
    pos = 1
    for case_index in range(1, case_count + 1):
        serve_percent = int(tokens[pos])
        receive_percent = int(tokens[pos + 1])
        pos += 2
        lines.append(f"Case #{case_index}: {match_percent_text(serve_percent, receive_percent)}\n")
    return "".join(lines)


def make_case(pairs):
    header = [str(len(pairs))]
    body = [f"{serve_percent} {receive_percent}" for serve_percent, receive_percent in pairs]
    return "\n".join(header + body) + "\n"


def sanity_check():
    assert match_percent_text(50, 50) == "50.0000%"
    assert match_percent_text(51, 51) == "63.5654%"
    assert match_percent_text(1, 99) == "50.0000%"
    assert match_percent_text(99, 2) == "99.8125%"


def build_suite():
    sanity_check()
    suite = Suite(
        "TENNIS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n50 50\n51 51\n")

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "single_even", make_case([(50, 50)]))
    suite.add("02_tiny", "single_min", make_case([(1, 1)]))
    suite.add("02_tiny", "single_max", make_case([(99, 99)]))
    suite.add("02_tiny", "two_asymmetric", make_case([(1, 99), (99, 1)]))

    suite.add("03_boundary", "corners", make_case([
        (1, 1), (1, 2), (2, 1), (1, 98), (98, 1), (1, 99), (99, 1),
        (98, 98), (98, 99), (99, 98), (99, 99),
    ]))
    suite.add("03_boundary", "near_even", make_case([
        (49, 49), (49, 50), (50, 49), (50, 50), (50, 51), (51, 50),
        (51, 51), (49, 51), (51, 49), (48, 52), (52, 48),
    ]))
    suite.add("03_boundary", "one_digit_vs_two", make_case([
        (9, 9), (9, 10), (10, 9), (10, 10), (1, 10), (10, 1), (9, 99), (99, 9),
    ]))

    suite.add("04_structured", "diagonal_all", make_case([(p, p) for p in range(1, 100)]))
    suite.add("04_structured", "antidiagonal_all", make_case([(p, 100 - p) for p in range(1, 100)]))
    suite.add("04_structured", "row_fixed_50", make_case([(50, p) for p in range(1, 100)]))
    suite.add("04_structured", "col_fixed_50", make_case([(p, 50) for p in range(1, 100)]))
    suite.add("04_structured", "alternating", make_case(
        [(1, 99) if i % 2 == 0 else (99, 1) for i in range(120)]
    ))
    suite.add("04_structured", "reverse_diag", make_case([(p, p) for p in range(99, 0, -1)]))

    suite.add("05_adversarial", "cancellation_pairs", make_case([
        (1, 99), (99, 1), (2, 98), (98, 2), (3, 97), (97, 3),
        (4, 96), (96, 4), (5, 95), (95, 5), (1, 98), (98, 1),
        (2, 99), (99, 2), (99, 3), (3, 99),
    ]))
    suite.add("05_adversarial", "swapped_pairs_block", make_case(
        [(p, 100 - p + 1) for p in range(2, 99)] + [(100 - p + 1, p) for p in range(2, 99)]
    ))

    def make_random_block(rng, per_seed):
        pairs = []
        for idx in range(per_seed):
            if idx % 10 == 0:
                serve_p = rng.choice([1, 2, 49, 50, 51, 98, 99])
                recv_p = rng.choice([1, 2, 49, 50, 51, 98, 99])
            else:
                serve_p = rng.randint(1, 99)
                recv_p = rng.randint(1, 99)
            pairs.append((serve_p, recv_p))
        return make_case(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        values = [1, 2, 49, 50, 51, 98, 99]
        pairs = [(m, y) for m in values for y in values]
        yield ("small_grid_7x7", make_case(pairs))
        full_pairs = [(m, y) for m in range(1, 100) for y in range(1, 100)]
        yield ("all_9801_pairs", make_case(full_pairs))

    suite.exhaustive_cases(make_exhaustive)

    max_in_pairs = [(10 + (i % 90), 10 + ((i * 7 + 13) % 90)) for i in range(10000)]
    suite.add("08_max_input", "all_two_digits_10000", make_case(max_in_pairs))

    max_out_pairs = [(99, 99)] * 10000
    suite.add("09_max_output", "all_100_percent_10000", make_case(max_out_pairs))

    suite.add("10_format", "blank_lines", "3\n\n50 50\n\n51 51\n\n1 99\n\n")
    suite.add("10_format", "extra_spaces", "  3  \n   50    50  \n 51\t51 \n  1   99\n")
    suite.add("10_format", "crlf_lines", "2\r\n50 50\r\n51 51\r\n", raw=True, expected=oracle("2\n50 50\n51 51\n"))

    suite.add("11_state", "repeated_identical", make_case([(51, 51)] * 500))
    suite.add("11_state", "mixed_reset", make_case(
        [(99, 99), (1, 1), (99, 99), (1, 1), (50, 50), (51, 51), (99, 2), (2, 99)] * 50
    ))

    suite.add("12_numeric", "extreme_ratios", make_case([
        (1, 1), (1, 2), (2, 1), (1, 99), (99, 1), (1, 50), (50, 1),
        (99, 50), (50, 99), (99, 98), (98, 99), (99, 99),
    ]))
    suite.add("12_numeric", "monotonic_steps", make_case(
        [(50, y) for y in range(1, 100)] + [(m, 50) for m in range(1, 100)]
    ))

    all_distinct = [(m, y) for m in range(1, 100) for y in range(1, 100)]
    extra_199 = [(99 - (i % 99), 1 + (i % 99)) for i in range(199)]
    suite.add("13_long_run", "full_domain_plus_199", make_case(all_distinct + extra_199))

    extreme_cycle = [
        (1, 1), (99, 99), (1, 99), (99, 1), (7, 89), (11, 93),
        (9, 65), (35, 91), (99, 2), (2, 99), (50, 50), (51, 51),
    ]
    extreme_pairs = [extreme_cycle[i % len(extreme_cycle)] for i in range(10000)]
    suite.add("14_extreme", "combined_10000_edges", make_case(extreme_pairs))

    no_nl_text = "3\n50 50\n51 51\n99 2"
    suite.add("15_envelope", "no_trailing_newline", no_nl_text, raw=True, expected=oracle(no_nl_text))
    lead_zero_text = "0003\n050 050\n051 051\n009 065\n"
    suite.add("15_envelope", "leading_zeros", lead_zero_text, raw=True, expected=oracle(lead_zero_text))
    mixed_ws_text = "\t2\r\n \t50\t 50 \r\n\r\n51   51\t"
    suite.add("15_envelope", "tabs_crlf_no_eof_nl", mixed_ws_text, raw=True, expected=oracle(mixed_ws_text))
    single_line_text = "4 50 50 51 51 1 99 99 1\n"
    suite.add("15_envelope", "single_line_tokens", single_line_text, raw=True, expected=oracle(single_line_text))

    suite.skip(
        "16_recursion",
        "Fixed five-set and six-game tennis probability formulas need no recursion or deep chain.",
    )
    suite.skip(
        "17_memory",
        "Only scalar point percentages M and Y in 1..99 exist, so no large allocation is needed.",
    )

    suite.add("18_precision", "rounding_boundaries", make_case([
        (7, 89), (11, 93), (89, 7), (93, 11),
        (29, 65), (35, 71), (65, 29), (71, 35),
        (9, 65), (65, 9), (35, 91), (91, 35),
        (1, 99), (99, 1), (2, 98), (98, 2),
        (1, 1), (99, 99), (50, 50),
    ]))
    suite.add("18_precision", "symmetry_check_pairs", make_case([
        (m, y) for m in [1, 7, 13, 29, 37, 50, 63, 71, 87, 93, 99]
        for y in [2, 11, 25, 49, 51, 75, 89, 98]
    ]))

    suite.skip(
        "19_collision",
        "Point percentages M and Y lie in 1..99 and use direct array indexing with no hash container.",
    )

    suite.add("20_heuristic_trap", "avg_game_rate_trap", make_case([
        (99, 2), (2, 99), (98, 3), (3, 98), (95, 6), (6, 95),
        (80, 21), (21, 80), (60, 41), (41, 60), (45, 56), (56, 45),
        (51, 51), (52, 52), (55, 55), (49, 49), (48, 48), (45, 45),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
