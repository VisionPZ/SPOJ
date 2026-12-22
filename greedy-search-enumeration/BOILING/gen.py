#!/usr/bin/env python3
from collections import Counter
from fractions import Fraction
from itertools import product
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_threshold(token):
    token = token.strip()
    whole, dot, frac = token.partition(".")
    if not dot:
        return int(whole), 1
    whole_val = int(whole) if whole else 0
    if not frac:
        return whole_val, 1
    den = 10 ** len(frac)
    num = whole_val * den + int(frac)
    common = math.gcd(num, den)
    return num // common, den // common


def parse_input(text):
    tokens = text.split()
    t_num, t_den = parse_threshold(tokens[0])
    count = int(tokens[1])
    weights = [int(value) for value in tokens[2:2 + count]]
    if len(weights) != count:
        raise ValueError("input weight count mismatch")
    return t_num, t_den, weights


def oracle_value(t_num, t_den, weights):
    piece_count = len(weights)
    if piece_count <= 1:
        return 0
    min_weight = min(weights)
    max_weight = max(weights)
    if min_weight * t_den > max_weight * t_num:
        return 0
    freq_items = sorted(Counter(weights).items())
    total_weight = sum(weights)
    best_cuts = 500
    for pivot_weight, _ in freq_items:
        max_k = (pivot_weight * (piece_count + best_cuts - 1)) // total_weight
        if max_k > best_cuts:
            max_k = best_cuts
        min_k = (pivot_weight * t_num) // (min_weight * t_den) + 1
        if min_k < 1:
            min_k = 1
        for pivot_parts in range(min_k, max_k + 1):
            if pivot_parts - 1 >= best_cuts:
                break
            cur_cuts = 0
            feasible = True
            t_pivot = t_num * pivot_weight
            for weight, multiplicity in freq_items:
                num_min = pivot_parts * weight
                low_parts = (num_min + pivot_weight - 1) // pivot_weight
                high_parts = (t_den * num_min - 1) // t_pivot
                if low_parts > high_parts:
                    feasible = False
                    break
                cur_cuts += multiplicity * (low_parts - 1)
                if cur_cuts >= best_cuts:
                    feasible = False
                    break
            if feasible and cur_cuts < best_cuts:
                best_cuts = cur_cuts
    if best_cuts >= 500:
        raise ValueError("no valid solution under 500 cuts")
    return best_cuts


def brute_force_value(t_num, t_den, weights):
    count = len(weights)
    target_ratio = Fraction(t_num, t_den)
    for cuts in range(0, 16):
        wanted = count + cuts
        for counts in product(range(1, cuts + 2), repeat=count):
            if sum(counts) != wanted:
                continue
            pieces = [Fraction(weight, parts) for weight, parts in zip(weights, counts)]
            if min(pieces) > target_ratio * max(pieces):
                return cuts
    raise ValueError("no brute-force answer under 16 cuts")


def oracle(text):
    t_num, t_den, weights = parse_input(text)
    return f"{oracle_value(t_num, t_den, weights)}\n"


def fmt_case(threshold, weights, sep=" ", trailing="\n"):
    body = sep.join(str(weight) for weight in weights)
    return f"{threshold} {len(weights)}\n{body}{trailing}"


SAMPLE = "0.99 3\n2000 3000 4000\n"
SAMPLE_OUT = "6\n"
SAMPLE_TWO = "0.80 2\n1000 1400\n"
SAMPLE_TWO_OUT = "3\n"

assert oracle(SAMPLE) == SAMPLE_OUT
assert brute_force_value(99, 100, [2000, 3000, 4000]) == 6
assert oracle(SAMPLE_TWO) == SAMPLE_TWO_OUT
assert brute_force_value(80, 100, [1000, 1400]) == 3
assert oracle("0.99 1\n1000\n") == "0\n"
assert oracle("0.99 2\n1000 1000\n") == "0\n"
assert oracle("0.51 2\n51 100\n") == str(brute_force_value(51, 100, [51, 100])) + "\n"
assert oracle("0.75 3\n3 4 5\n") == str(brute_force_value(75, 100, [3, 4, 5])) + "\n"


def make_random_case(rng, per_seed):
    mode = rng.randrange(4)
    threshold_h = rng.randint(51, 99)
    threshold = f"0.{threshold_h:02d}"
    if mode == 0:
        count = rng.randint(2, min(per_seed, 100))
        base = rng.randint(50000, 450000)
        weights = [base] * count
        to_bump = rng.randint(0, min(count - 1, 200))
        for idx in range(to_bump):
            weights[idx] = rng.randint(base, min(999999, int(base * 2.2)))
        rng.shuffle(weights)
    elif mode == 1:
        count = rng.randint(2, min(per_seed, 200))
        base = rng.randint(1000, 500000)
        spread = max(1, int(base * (100 - threshold_h) / 100) + rng.randint(0, max(1, base // 10)))
        weights = [min(999999, max(1, base + rng.randint(0, spread))) for _ in range(count)]
    elif mode == 2:
        count = rng.randint(2, min(per_seed, 40))
        small = rng.randint(500, 50000)
        weights = [small] * count
        outliers = rng.randint(1, min(count, 6))
        for idx in range(outliers):
            mult = rng.uniform(1.01, min(8.0, 400.0 / count + 1.0))
            weights[idx] = min(999999, max(1, int(small * mult)))
        rng.shuffle(weights)
    else:
        count = rng.randint(2, min(per_seed, 120))
        pool_size = rng.randint(2, 6)
        base = rng.randint(10000, 300000)
        pool = [min(999999, max(1, base + rng.randint(0, base))) for _ in range(pool_size)]
        weights = [rng.choice(pool) for _ in range(count)]
    for _ in range(50):
        try:
            oracle_value(threshold_h, 100, weights)
            return fmt_case(threshold, weights)
        except ValueError:
            hi = max(weights)
            lo = min(weights)
            target = (hi + lo) // 2
            for idx, value in enumerate(weights):
                if value == hi:
                    weights[idx] = max(lo, target)
    base = rng.randint(10000, 500000)
    span = max(1, (base * (100 - threshold_h)) // 120)
    weights = [base + rng.randint(0, span) for _ in range(rng.randint(2, 60))]
    return fmt_case(threshold, weights)


def make_exhaustive():
    cases = []
    for w1 in range(1, 6):
        for w2 in range(w1, 6):
            label = f"p_{w1}_{w2}"
            cases.append((label, fmt_case("0.80", [w1, w2])))
    return cases


def build():
    max_input_bytes = len(fmt_case("0.99", [999999] * 1000))
    max_output_bytes = len("499\n")
    suite = Suite(
        "BOILING",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "sample_two", SAMPLE_TWO)
    suite.add("02_tiny", "one_min", fmt_case("0.51", [1]))
    suite.add("02_tiny", "one_max", fmt_case("0.99", [999999]))
    suite.add("02_tiny", "two_equal_min", fmt_case("0.99", [1, 1]))
    suite.add("02_tiny", "two_half", fmt_case("0.51", [1, 2]))

    suite.add("03_boundary", "t51_exact", fmt_case("0.51", [51, 100]))
    suite.add("03_boundary", "t51_above", fmt_case("0.51", [52, 100]))
    suite.add("03_boundary", "t99_exact", fmt_case("0.99", [99, 100]))
    suite.add("03_boundary", "t99_above", fmt_case("0.99", [9901, 10000]))
    suite.add("03_boundary", "n1000_all_one", fmt_case("0.99", [1] * 1000))
    suite.add("03_boundary", "n2_max_cuts_1_505", fmt_case("0.99", [1, 505]))
    suite.add("03_boundary", "n2_max_cuts_2_1009", fmt_case("0.99", [2, 1009]))

    suite.add("04_structured", "sorted_asc", fmt_case("0.90", [1000 + i * 5 for i in range(40)]))
    suite.add("04_structured", "sorted_desc", fmt_case("0.90", [1000 + (39 - i) * 5 for i in range(40)]))
    suite.add("04_structured", "all_equal_mid", fmt_case("0.99", [123456] * 500))
    suite.add("04_structured", "alternating_pairs", fmt_case("0.80", [1000, 1400] * 100), expected="300\n")
    suite.add("04_structured", "clustered_three", fmt_case("0.85", [1000] * 50 + [1500] * 50 + [2000] * 50))
    suite.add("04_structured", "arithmetic_tight", fmt_case("0.75", [5000 + i * 50 for i in range(60)]))

    suite.add("05_adversarial", "many_ties_max", fmt_case("0.99", [500000] * 501 + [999999] * 499), expected="499\n")
    suite.add("05_adversarial", "single_huge_split", fmt_case("0.99", [2000, 998000]))
    suite.add("05_adversarial", "multi_round_same", fmt_case("0.90", [100, 300, 1700]))
    suite.add("05_adversarial", "equal_tie_cascade", fmt_case("0.95", [1000] * 10 + [2000] * 10 + [4000] * 10))
    suite.add("05_adversarial", "near_unit_spread", fmt_case("0.98", [500000 + i * 10 for i in range(501)] + [990000 + i * 10 for i in range(499)]))

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_999999", fmt_case("0.99", [999999] * 1000), expected="0\n")
    suite.add("08_max_input", "half_999998_999999", fmt_case("0.99", [999998] * 499 + [999999] * 501), expected="0\n")

    suite.add("09_max_output", "two_499", fmt_case("0.99", [3, 1514]))
    suite.add("09_max_output", "thousand_499", fmt_case("0.99", [499998] * 501 + [999996] * 499))

    suite.add("10_format", "extra_spaces_blanks", "\n  0.99   3  \n\n  2000   3000    4000  \n\n", expected="6\n", raw=True)
    suite.add("10_format", "crlf_multiline", "0.80 2\r\n1000\r\n1400\r\n", expected="3\n", raw=True)
    suite.add("10_format", "one_per_line", fmt_case("0.99", [2000, 3000, 4000], sep="\n"), expected="6\n")

    suite.add("11_state", "repeated_pairs_small", fmt_case("0.99", [1000, 2000] * 499))
    suite.add("11_state", "mixed_blocks_equal", fmt_case("0.99", [500000] * 250 + [999999] * 250 + [500000] * 251 + [999999] * 249), expected="499\n")

    suite.add("12_numeric", "large_product_20k", fmt_case("0.99", [20000, 999999]))
    suite.add("12_numeric", "large_product_1999", fmt_case("0.99", [1999, 999499]))
    suite.add("12_numeric", "large_ratio_100k", fmt_case("0.99", [100000, 999999]))
    suite.add("12_numeric", "max_weight_pair", fmt_case("0.99", [500000, 999999]))

    suite.add("13_long_run", "n1000_cuts499_max", fmt_case("0.99", [499990] * 501 + [999980] * 499), expected="499\n")
    suite.add("13_long_run", "n1000_distinct_499", fmt_case("0.99", [500000 + i for i in range(501)] + [999501 + i for i in range(499)]))

    suite.add("14_extreme", "all_maxima_legal", fmt_case("0.99", [499999] * 501 + [999999] * 499), expected="499\n")

    suite.add("15_envelope", "no_trailing_newline", "0.99 3\n2000 3000 4000", expected="6\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0.99 0003\n002000 003000 004000\n", expected="6\n", raw=True)
    suite.add("15_envelope", "tabs_crlf_trailing", "\t0.99\t3  \r\n2000\t3000\t4000   ", expected="6\n", raw=True)
    suite.add("15_envelope", "one_decimal_threshold", "0.8 2\n1000 1400\n", expected="3\n", raw=True)
    suite.add("15_envelope", "trailing_zero_threshold", "0.8000 2\n1000 1400\n", expected="3\n", raw=True)

    suite.skip(
        "16_recursion",
        "The problem specifies a flat list of at most 1000 independent vegetable weights and has no tree, graph, or recursive structure; the solver uses an iterative binary heap.",
    )

    suite.add("17_memory", "distinct_1000_weights", fmt_case("0.99", [999000 + i for i in range(1000)]))

    suite.add("18_precision", "exact_080", fmt_case("0.80", [800, 1000]))
    suite.add("18_precision", "just_over_080", fmt_case("0.80", [801, 1000]), expected="0\n")
    suite.add("18_precision", "exact_075", fmt_case("0.75", [3, 4]))
    suite.add("18_precision", "just_over_075", fmt_case("0.75", [3001, 4000]), expected="0\n")
    suite.add("18_precision", "just_over_099", fmt_case("0.99", [990000, 999999]), expected="0\n")
    suite.add("18_precision", "just_under_099", fmt_case("0.99", [989999, 999999]))
    suite.add("18_precision", "ieee_057", fmt_case("0.57", [570000, 999999]), expected="0\n")
    suite.add("18_precision", "ieee_058", fmt_case("0.58", [580000, 999999]), expected="0\n")
    suite.add("18_precision", "exact_067", fmt_case("0.67", [201, 300]))

    suite.skip(
        "19_collision",
        "The problem stores at most 1000 positive integer weights in a binary heap ordered by exact rational value and uses no hash table, hash set, or hash-keyed container.",
    )

    suite.add("20_heuristic_trap", "cut_both_1001_1401", fmt_case("0.80", [1001, 1401]), expected="3\n")
    suite.add("20_heuristic_trap", "proportional_trap", fmt_case("0.70", [1000, 1900, 2900]))
    suite.add("20_heuristic_trap", "largest_orig_trap", fmt_case("0.80", [1000, 1200, 3500]))
    suite.add("20_heuristic_trap", "uniform_count_trap", fmt_case("0.85", [100, 100, 100, 195, 295]))

    suite.write()


if __name__ == "__main__":
    build()
