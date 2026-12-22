#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 50
MAX_P = 1_000_000
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * len(f"{MAX_P} 9\n")
MAX_OUTPUT_BYTES = MAX_T * (MAX_P + 1)


def find_cycle_by_carry(digit_count, multiplier):
    for last_digit in range(1, 10):
        digits_rev = []
        current = last_digit
        carry = 0
        while True:
            digits_rev.append(str(current))
            product = current * multiplier + carry
            next_digit = product % 10
            carry = product // 10
            current = next_digit
            if current == last_digit and carry == 0:
                break
        period = len(digits_rev)
        if digit_count % period != 0:
            continue
        if digits_rev[-1] == "0":
            continue
        cycle = "".join(reversed(digits_rev))
        return cycle
    return None


def solve_pair(digit_count, multiplier):
    cycle = find_cycle_by_carry(digit_count, multiplier)
    if cycle is None:
        return "Impossible"
    return cycle * (digit_count // len(cycle))


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        digit_count = int(tokens[pos])
        multiplier = int(tokens[pos + 1])
        pos += 2
        out.append(solve_pair(digit_count, multiplier))
    return "\n".join(out) + "\n"


def format_cases(pairs):
    lines = [str(len(pairs))]
    for digit_count, multiplier in pairs:
        lines.append(f"{digit_count} {multiplier}")
    return "\n".join(lines) + "\n"


def max_valid_p(period):
    return (MAX_P // period) * period


def brute_check():
    for multiplier in range(1, 10):
        denom = 10 * multiplier - 1
        for digit_count in range(1, 45):
            expected = None
            for last_digit in range(1, 10):
                numerator = last_digit * (10 ** digit_count - 1)
                if numerator % denom == 0:
                    candidate = numerator // denom
                    text = str(candidate)
                    if len(text) == digit_count and text[0] != "0":
                        rotated = int(text[-1] + text[:-1])
                        if rotated == candidate * multiplier:
                            expected = text
                            break
            got = solve_pair(digit_count, multiplier)
            want = "Impossible" if expected is None else expected
            assert got == want, f"mismatch p={digit_count} x={multiplier}: {got} != {want}"
    assert solve_pair(6, 5) == "142857"
    assert solve_pair(1, 2) == "Impossible"
    assert solve_pair(6, 4) == "102564"
    assert solve_pair(42, 5).startswith("102040")


def main():
    brute_check()
    suite = Suite(
        "SIRNUMS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
        max_total_bytes=256 * 1024 * 1024,
    )

    suite.sample("3\n6 5\n1 2\n6 4\n")

    suite.add("02_tiny", "min_possible", format_cases([(1, 1)]))
    suite.add("02_tiny", "min_impossible", format_cases([(1, 9)]))
    suite.add("02_tiny", "small_all_x", format_cases([(1, x) for x in range(1, 10)] + [(2, x) for x in range(1, 10)]))

    boundary_pairs = [
        (1, 1), (1, 2), (2, 1), (6, 4), (6, 5), (5, 5), (7, 5),
        (17, 2), (18, 2), (19, 2),
        (27, 3), (28, 3), (29, 3),
        (41, 5), (42, 5), (43, 5),
        (57, 6), (58, 6), (59, 6),
        (21, 7), (22, 7), (23, 7),
        (12, 8), (13, 8), (14, 8),
        (43, 9), (44, 9), (45, 9),
        (MAX_P - 1, 1), (MAX_P, 1), (MAX_P, 9),
        (999999, 8), (999996, 4), (999996, 5), (999978, 5),
    ]
    suite.add("03_boundary", "periods_and_limits", format_cases(boundary_pairs))
    suite.add("03_boundary", "buffer_edges", format_cases([
        (262142, 1), (262143, 1), (262144, 1), (262145, 1),
        (262102, 6), (262160, 6),
    ]))

    suite.add("04_structured", "all_x_at_six", format_cases([(6, x) for x in range(1, 10)] * 5))
    suite.add("04_structured", "multiples_of_six", format_cases([(6 * k, 4) for k in range(1, 26)] + [(6 * k, 5) for k in range(1, 26)]))
    suite.add("04_structured", "alternating_valid_invalid", format_cases(
        [(18 if i % 2 == 0 else 17, 2) for i in range(50)]
    ))

    periods = {1: 1, 2: 18, 3: 28, 4: 6, 5: 42, 6: 58, 7: 22, 8: 13, 9: 44}
    adv_pairs = []
    for x in range(2, 10):
        per = periods[x]
        adv_pairs.append((per, x))
        adv_pairs.append((per - 1, x))
        adv_pairs.append((per + 1, x))
        adv_pairs.append((max_valid_p(per), x))
    adv_pairs.extend([(6, 5), (12, 5), (36, 5), (42, 5), (48, 5), (84, 5)])
    suite.add("05_adversarial", "mod_edges_and_x5_split", format_cases(adv_pairs[:MAX_T]))
    suite.add("05_adversarial", "all_impossible", format_cases([(1000000 - i, 9) for i in range(20)] + [(1000000 - i, 6) for i in range(20)] + [(999997, 2), (999995, 3), (999995, 4), (999995, 5), (999995, 7), (999995, 8), (1, 2), (2, 3), (3, 4), (4, 5)]))

    def make_random_block(rng, count):
        pairs = []
        used_count = min(count, MAX_T)
        for _ in range(used_count):
            mode = rng.randrange(10)
            x = rng.randint(1, 9)
            if mode < 3:
                p = rng.randint(1, 200)
            elif mode < 6:
                per = 6 if (x == 5 and rng.randrange(2) == 0) else periods[x]
                p = rng.randint(1, max(1, 2000 // per)) * per
            elif mode < 9:
                p = rng.randint(1, MAX_P)
            else:
                per = 6 if (x == 5 and rng.randrange(2) == 0) else periods[x]
                p = rng.randint(1, max(1, 20000 // per)) * per
            pairs.append((p, x))
        return format_cases(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_T)

    exhaustive_pairs = []
    for p in range(1, 9):
        for x in range(1, 10):
            exhaustive_pairs.append((p, x))
    suite.add("07_exhaustive", "p1_to_p5_all_x", format_cases(exhaustive_pairs[:45]))
    suite.add("07_exhaustive", "p6_to_p8_all_x", format_cases(exhaustive_pairs[45:]))
    suite.add("07_exhaustive", "p9_to_p18_x2", format_cases([(p, 2) for p in range(9, 19)]))
    suite.add("07_exhaustive", "p1_to_p44_x5", format_cases([(p, 5) for p in range(1, 45)]))
    suite.add("07_exhaustive", "p1_to_p50_x6", format_cases([(p, 6) for p in range(1, 51)]))
    suite.add("07_exhaustive", "p51_to_p60_x6", format_cases([(p, 6) for p in range(51, 61)]))
    suite.add("07_exhaustive", "p1_to_p46_x9", format_cases([(p, 9) for p in range(1, 47)]))
    suite.add("07_exhaustive", "p1_to_p30_x3", format_cases([(p, 3) for p in range(1, 31)]))
    suite.add("07_exhaustive", "p1_to_p25_x7", format_cases([(p, 7) for p in range(1, 26)]))
    suite.add("07_exhaustive", "p1_to_p16_x8", format_cases([(p, 8) for p in range(1, 17)]))

    suite.add("08_max_input", "max_50_lines_max_digits", format_cases([(MAX_P, 9)] * MAX_T))

    suite.add("09_max_output", "max_50_million_digits", format_cases([(MAX_P, 1)] * MAX_T))

    suite.add(
        "10_format",
        "spaces_blank_lines_crlf",
        "  4 \r\n\r\n  6   5  \r\n\t1\t2\r\n\r\n6 4   \r\n42   5\r\n",
        raw=True,
        expected=oracle("4\n6 5\n1 2\n6 4\n42 5\n"),
    )
    suite.add(
        "10_format",
        "leading_trailing_whitespace",
        "\n\n3\n\n  18   2\n\n  44   9 \n\n  13   8\n\n",
        raw=True,
        expected=oracle("3\n18 2\n44 9\n13 8\n"),
    )

    suite.add(
        "11_state",
        "repeated_mixed_blocks",
        format_cases([(6, 5), (6, 4), (42, 5), (6, 5), (1, 2), (18, 2), (6, 5), (1, 1), (44, 9), (42, 5)] * 5),
    )

    suite.add(
        "12_numeric",
        "max_p_and_multiples",
        format_cases([
            (1, 1), (1, 9), (2, 1), (5, 1), (6, 4), (6, 5), (13, 8), (18, 2),
            (22, 7), (28, 3), (42, 5), (44, 9), (58, 6), (999978, 5),
            (999978, 6), (999988, 7), (999988, 9), (999990, 2), (999992, 3),
            (999996, 4), (999996, 5), (999999, 8), (1000000, 1), (1000000, 9),
        ]),
    )

    long_run_pairs = []
    for i in range(MAX_T):
        x = [6, 9, 5, 3, 7, 2, 8, 4, 1][i % 9]
        per = 6 if (x == 5 and i % 18 == 11) else periods[x]
        long_run_pairs.append((max_valid_p(per), x))
    suite.add("13_long_run", "fifty_near_million_all_periods", format_cases(long_run_pairs))

    extreme_pairs = []
    for i in range(MAX_T):
        if i % 10 == 0:
            extreme_pairs.append((MAX_P, 9))
        elif i % 10 == 1:
            extreme_pairs.append((MAX_P, 1))
        elif i % 10 == 2:
            extreme_pairs.append((999978, 6))
        elif i % 10 == 3:
            extreme_pairs.append((999978, 5))
        elif i % 10 == 4:
            extreme_pairs.append((999996, 5))
        elif i % 10 == 5:
            extreme_pairs.append((999996, 4))
        elif i % 10 == 6:
            extreme_pairs.append((999999, 8))
        elif i % 10 == 7:
            extreme_pairs.append((999992, 3))
        elif i % 10 == 8:
            extreme_pairs.append((999990, 2))
        else:
            extreme_pairs.append((999988, 7))
    suite.add("14_extreme", "combined_max_p_and_x", format_cases(extreme_pairs))

    suite.add(
        "15_envelope",
        "no_trailing_newline_leading_zeros",
        "000003\t0000000000000006\t05\r\n   0001   001   \r\n000042 00000000005",
        raw=True,
        expected=oracle("3\n6 5\n1 1\n42 5\n"),
    )
    suite.add(
        "15_envelope",
        "tabs_and_huge_leading_zero_token",
        "0" * 400 + "2\t" + "0" * 100 + "6\t" + "0" * 50 + "4\n" + "0" * 200 + "1000000\t000000009",
        raw=True,
        expected=oracle("2\n6 4\n1000000 9\n"),
    )

    suite.skip(
        "16_recursion",
        "SIRNUMS uses iterative binary exponentiation and long division with zero recursion depth.",
    )
    suite.add(
        "17_memory",
        "max_single_line_all_x",
        format_cases([
            (1000000, 1), (999999, 8), (999996, 4), (999996, 5),
            (999992, 3), (999990, 2), (999988, 7), (999988, 9),
            (999978, 5), (999978, 6),
        ]),
    )
    suite.skip(
        "18_precision",
        "SIRNUMS uses only exact integer modular arithmetic and digit division with no floating-point math.",
    )
    suite.skip(
        "19_collision",
        "SIRNUMS uses no hash tables, sets, or maps; it indexes a fixed modulus up to 89 directly.",
    )
    suite.add(
        "20_heuristic_trap",
        "x5_prefers_d5_over_d7_when_42_divides_p",
        format_cases([(6, 5), (12, 5), (18, 5), (24, 5), (30, 5), (36, 5), (42, 5), (84, 5), (126, 5), (999978, 5), (999996, 5)]),
    )

    suite.write()


if __name__ == "__main__":
    main()
