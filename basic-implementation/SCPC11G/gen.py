#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_UP
import itertools
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 50
MAX_S = 50
MAX_CASES = 100000
MAX_INPUT_BYTES = 600000
MAX_OUTPUT_BYTES = 1000000

SAMPLE_INPUT = """2 1
3 2
4 0
4 1
10 10
14 9
30 14
"""

SAMPLE_OUTPUT = """50.00000
76.92308
0.00000
33.33333
99.99831
98.65515
95.16071
"""


def exact_percent_table():
    table = {}
    for people in range(1, MAX_N + 1):
        terms = [math.comb(people, taken) << (people - taken) for taken in range(people + 1)]
        prefix = terms[0]
        for stock in range(MAX_S + 1):
            if stock == 0:
                table[(people, stock)] = "0.00000"
            elif stock > people:
                table[(people, stock)] = "100.00000"
            else:
                numerator = prefix
                denominator = prefix + terms[stock]
                scaled = numerator * 10000000
                quotient, remainder = divmod(scaled, denominator)
                if remainder * 2 >= denominator:
                    quotient += 1
                whole, frac = divmod(quotient, 100000)
                table[(people, stock)] = f"{whole}.{frac:05d}"
                prefix = denominator
    return table


ANSWER_TABLE = exact_percent_table()


def brute_force_percent(people, stock):
    total_valid = 0
    favorable = 0
    for seq in itertools.product((0, 1, 2), repeat=people):
        indomie_count = seq.count(2)
        if indomie_count <= stock:
            total_valid += 1
            if indomie_count < stock:
                favorable += 1
    if stock == 0:
        return "0.00000"
    value = (Decimal(favorable) * Decimal(100)) / Decimal(total_valid)
    return str(value.quantize(Decimal("0.00001"), rounding=ROUND_HALF_UP))


def verify_oracle():
    for people in range(1, 7):
        for stock in range(0, people + 2):
            assert ANSWER_TABLE[(people, stock)] == brute_force_percent(people, stock)
    sample_lines = []
    for line in SAMPLE_INPUT.strip().splitlines():
        people, stock = map(int, line.split())
        sample_lines.append(ANSWER_TABLE[(people, stock)])
    assert "\n".join(sample_lines) + "\n" == SAMPLE_OUTPUT
    assert ANSWER_TABLE[(42, 27)] == "99.99704"
    assert ANSWER_TABLE[(50, 0)] == "0.00000"
    assert ANSWER_TABLE[(50, 50)] == "100.00000"


def format_pairs(pairs):
    return "".join(f"{people} {stock}\n" for people, stock in pairs)


def oracle(text):
    tokens = text.split()
    out_lines = []
    for index in range(0, len(tokens) - 1, 2):
        people = int(tokens[index])
        stock = int(tokens[index + 1])
        out_lines.append(ANSWER_TABLE[(people, stock)])
    return "".join(line + "\n" for line in out_lines)


def closest_to_half_tie(limit):
    scored = []
    for people in range(1, MAX_N + 1):
        prefix = 0
        for stock in range(people + 1):
            term = math.comb(people, stock) << (people - stock)
            if stock == 0:
                prefix = term
                continue
            numerator = prefix
            denominator = prefix + term
            prefix = denominator
            _, remainder = divmod(numerator * 10000000, denominator)
            margin = abs(remainder / denominator - 0.5)
            scored.append((margin, people, stock))
    scored.sort()
    return [(people, stock) for _, people, stock in scored[:limit]]


def make_random_block(rng, per_seed):
    pairs = []
    for index in range(per_seed):
        if index % 5 == 0:
            people = rng.randint(1, 12)
            stock = rng.randint(0, people + 3)
        elif index % 5 == 1:
            people = rng.randint(35, MAX_N)
            stock = rng.randint(0, MAX_S)
        else:
            people = rng.randint(1, MAX_N)
            stock = rng.randint(0, MAX_S)
        pairs.append((people, stock))
    return format_pairs(pairs)


def make_exhaustive():
    for people_start in (1, 11, 21, 31, 41):
        pairs = []
        for people in range(people_start, people_start + 10):
            for stock in range(0, MAX_S + 1):
                pairs.append((people, stock))
        yield f"n_{people_start:02d}_{people_start + 9:02d}", format_pairs(pairs)
    small_pairs = [(people, stock) for people in range(1, 9) for stock in range(0, 10)]
    yield "small_n1_8_s0_9", format_pairs(small_pairs)


def build_suite():
    verify_oracle()
    suite = Suite(
        "SCPC11G",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_s0", "1 0\n")
    suite.add("02_tiny", "n1_s1", "1 1\n")
    suite.add("02_tiny", "n1_s2", "1 2\n")
    suite.add("02_tiny", "n2_all", format_pairs([(2, 0), (2, 1), (2, 2), (2, 3)]))

    suite.add("03_boundary", "corners", format_pairs([
        (1, 0), (1, 1), (1, 2), (1, 50),
        (50, 0), (50, 1), (50, 48), (50, 49), (50, 50),
        (49, 48), (49, 49), (49, 50),
    ]))
    suite.add("03_boundary", "diagonal_eq", format_pairs([(k, k) for k in range(1, MAX_N + 1)]))
    suite.add("03_boundary", "diagonal_plus_one", format_pairs([(k, k + 1) for k in range(1, MAX_N)]))
    suite.add("03_boundary", "diagonal_minus_one", format_pairs([(k, k - 1) for k in range(1, MAX_N + 1)]))

    suite.add("04_structured", "ascending_n", format_pairs([(k, k // 2) for k in range(1, MAX_N + 1)]))
    suite.add("04_structured", "descending_n", format_pairs([(MAX_N + 1 - k, k - 1) for k in range(1, MAX_N + 1)]))
    suite.add("04_structured", "all_equal_mid", format_pairs([(50, 25)] * 200))
    suite.add("04_structured", "alternating_ext", format_pairs([(1, 0), (50, 50)] * 100))

    near_ties = closest_to_half_tie(40)
    suite.add("05_adversarial", "closest_rounding_ties", format_pairs(near_ties))
    suite.add("05_adversarial", "small_prob_tail", format_pairs([(k, 1) for k in range(1, MAX_N + 1)]))
    suite.add("05_adversarial", "saturation_tail", format_pairs([(50, s) for s in range(20, MAX_S + 1)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    two_digit_cycle = [
        (50, 50), (50, 49), (49, 50), (49, 49),
        (48, 48), (47, 46), (45, 45), (42, 27),
        (40, 35), (38, 30),
    ]
    max_in_pairs = [two_digit_cycle[index % len(two_digit_cycle)] for index in range(MAX_CASES)]
    suite.add("08_max_input", "two_digit_100k", format_pairs(max_in_pairs))

    full_pct_cycle = [(people, people + 1) for people in range(10, MAX_N)] + [(50, 50)]
    max_out_pairs = [full_pct_cycle[index % len(full_pct_cycle)] for index in range(MAX_CASES)]
    suite.add("09_max_output", "full_pct_100k", format_pairs(max_out_pairs))

    suite.add(
        "10_format",
        "blank_and_spaces",
        "\n  2   1  \n\n\t3\t2\n\n  4 0\n\n   10    10  \n\n",
    )
    suite.add(
        "10_format",
        "crlf_and_mixed",
        "2 1\r\n\r\n42 27\r\n 50\t0 \r\n14 9\r\n",
        raw=True,
        expected=oracle("2 1\n42 27\n50 0\n14 9\n"),
    )

    suite.add("11_state", "repeated_identical", format_pairs([(14, 9)] * 500))
    suite.add("11_state", "mixed_after_extreme", format_pairs([(50, 50), (1, 0), (42, 27), (1, 1), (50, 1)] * 100))

    suite.add("12_numeric", "pow3_50_band", format_pairs(
        [(people, stock) for people in (48, 49, 50) for stock in range(0, MAX_S + 1)]
    ))

    long_run_pairs = [
        (40 + (index % 11), 1 + (index * 7) % 50)
        for index in range(MAX_CASES)
    ]
    suite.add("13_long_run", "heavy_100k", format_pairs(long_run_pairs))

    extreme_cycle = [(50, 50), (50, 49), (50, 0), (50, 1), (42, 27), (49, 50), (10, 10), (30, 14)]
    extreme_pairs = [extreme_cycle[index % len(extreme_cycle)] for index in range(MAX_CASES)]
    suite.add("14_extreme", "combined_100k", format_pairs(extreme_pairs))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2 1\n42 27\n50 0",
        raw=True,
        expected=oracle("2 1\n42 27\n50 0\n"),
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "002 01\n004 00\n050 050\n042 027\n001 002\n",
    )
    suite.add(
        "15_envelope",
        "tabs_crlf_blanks",
        "  \t \r\n\t003\t\t02  \r\n   \r\n014\t009\t\r\n",
        raw=True,
        expected=oracle("3 2\n14 9\n"),
    )
    huge_zero_line = ("0" * 200) + "2 " + ("0" * 200) + "1\n" + ("0" * 180) + "50 " + ("0" * 180) + "50\n"
    suite.add("15_envelope", "padded_zero_tokens", huge_zero_line)

    suite.skip(
        "16_recursion",
        "Each SCPC11G test case gives only two independent integers N<=50 and S<=50 with no graph, tree, or recursive input structure.",
    )

    all_pairs = [(people, stock) for people in range(1, MAX_N + 1) for stock in range(0, MAX_S + 1)]
    suite.add("17_memory", "flush_cycles_all_pairs", format_pairs(all_pairs * 25))

    suite.add("18_precision", "ties_and_extremes", format_pairs(
        near_ties[:25] + [(1, 1), (4, 1), (10, 10), (14, 9), (30, 14), (50, 1), (50, 40), (50, 45), (50, 49)]
    ))

    suite.skip(
        "19_collision",
        "The SCPC11G input domain is only N in 1..50 and S in 0..50, so lookup uses a fixed 2D array with no hash container or key collisions.",
    )

    suite.add("20_heuristic_trap", "conditioning_and_edges", format_pairs([
        (2, 1), (3, 2), (4, 0), (4, 1), (10, 10), (10, 11),
        (50, 49), (50, 50), (1, 1), (1, 2), (5, 5), (5, 4),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
