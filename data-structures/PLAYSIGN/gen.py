#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def simulate_case(ball_count, mul_factor, offset_val, modulus):
    masses = [(mul_factor * i + offset_val) % modulus for i in range(1, ball_count + 1)]
    masses.sort()
    balance = masses[0]
    high = ball_count - 1
    turn = 1
    while high >= 1:
        if turn % 2 == 1:
            balance += masses[high]
        else:
            balance -= masses[high]
        high -= 1
        turn += 1
    return balance


def brute_greedy(masses):
    rem = list(masses)
    balance = 0
    turn = 0
    while rem:
        is_you = (turn % 2 == 0)
        best_val = None
        best_idx = -1
        best_next = 0
        for i, mass in enumerate(rem):
            for sign in (1, -1):
                candidate = balance + sign * mass
                score = abs(candidate)
                if best_val is None or (is_you and score < best_val) or (not is_you and score > best_val):
                    best_val = score
                    best_idx = i
                    best_next = candidate
        rem.pop(best_idx)
        balance = best_next
        turn += 1
    return abs(balance)


assert simulate_case(3, 1, 0, 10) == 2
assert simulate_case(4, 2, 1, 10) == 10
assert simulate_case(6, 3, 2, 6) == 7
assert simulate_case(5, 3, 1, 7) == brute_greedy([(3 * i + 1) % 7 for i in range(1, 6)])


def format_cases(cases):
    lines = [str(len(cases))]
    for ball_count, mul_factor, offset_val, modulus in cases:
        lines.append(str(ball_count))
        lines.append(f"{mul_factor} {offset_val} {modulus}")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines = []
    idx = 1
    for _ in range(case_count):
        ball_count = int(tokens[idx])
        mul_factor = int(tokens[idx + 1])
        offset_val = int(tokens[idx + 2])
        modulus = int(tokens[idx + 3])
        idx += 4
        out_lines.append(str(simulate_case(ball_count, mul_factor, offset_val, modulus)))
    return "\n".join(out_lines) + "\n"


def build_suite():
    suite = Suite(
        "PLAYSIGN",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=16987,
        max_output_bytes=4995,
    )

    suite.sample("2\n3\n1 0 10\n4\n2 1 10\n")

    suite.add("02_tiny", "single_zero", format_cases([(1, 1, 0, 1)]))
    suite.add("02_tiny", "single_nonzero", format_cases([(1, 3, 2, 7)]))
    suite.add("02_tiny", "pair_equal", format_cases([(2, 4, 1, 4)]))
    suite.add("02_tiny", "pair_distinct", format_cases([(2, 1, 0, 10)]))
    suite.add("02_tiny", "mod_one_five", format_cases([(5, 1, 0, 1)]))
    suite.add("02_tiny", "triple_zero_mod", format_cases([(3, 2, 0, 2)]))

    suite.add("03_boundary", "max_n_min_c", format_cases([(9999, 1, 0, 1)]))
    suite.add("03_boundary", "max_n_even_max", format_cases([(9998, 999, 999, 999)]))
    suite.add("03_boundary", "n_eq_c", format_cases([(999, 1, 0, 999)]))
    suite.add("03_boundary", "n_minus_one_c", format_cases([(998, 1, 0, 999)]))
    suite.add("03_boundary", "n_plus_one_c", format_cases([(1000, 1, 0, 999)]))
    suite.add("03_boundary", "b_edges", format_cases([
        (10, 999, 0, 999),
        (11, 999, 998, 999),
        (12, 1, 999, 999),
        (13, 998, 0, 999),
        (14, 998, 999, 999),
    ]))

    suite.add("04_structured", "all_equal_odd", format_cases([(15, 6, 5, 6)]))
    suite.add("04_structured", "all_equal_even", format_cases([(16, 6, 5, 6)]))
    suite.add("04_structured", "period_two_pair", format_cases([
        (100, 5, 1, 10),
        (101, 5, 1, 10),
        (100, 500, 999, 998),
        (101, 499, 997, 998),
    ]))
    suite.add("04_structured", "period_three", format_cases([
        (99, 4, 2, 12),
        (100, 4, 2, 12),
        (101, 333, 998, 999),
        (102, 666, 998, 999),
    ]))
    suite.add("04_structured", "ascending_wrap", format_cases([(25, 1, 0, 10), (99, 1, 0, 10)]))
    suite.add("04_structured", "descending_step", format_cases([(25, 9, 0, 10), (99, 9, 9, 10)]))

    primes = [997, 991, 983, 977, 971, 967, 953, 947, 941, 937]
    coprime_cases = [(9999 - (i % 2), primes[i % len(primes)] - 1 - (i % 5), (i * 73) % 1000, primes[i % len(primes)]) for i in range(50)]
    suite.add("05_adversarial", "coprime_primes", format_cases(coprime_cases))
    alt_parity = [(9998 + (i % 2), 996 - (i % 3), (i * 97) % 1000, 997) for i in range(100)]
    suite.add("05_adversarial", "alternating_parity", format_cases(alt_parity))
    divisors = [3, 9, 27, 37, 111, 333, 999]
    dup_cases = [(5000 + i, divisors[i % len(divisors)], (i * 13) % 999, 999) for i in range(50)]
    suite.add("05_adversarial", "heavy_duplicates", format_cases(dup_cases))
    zero_max_cases = [(40 + i, 998 if i % 2 == 0 else 499, 997 if i % 3 == 0 else 0, 998) for i in range(40)]
    suite.add("05_adversarial", "zero_and_max", format_cases(zero_max_cases))

    def make_random_block(rng, count):
        items = []
        for idx in range(count):
            if idx < 40:
                ball_count = rng.randint(1, 20)
                modulus = rng.randint(1, 15)
                mul_factor = rng.randint(1, 20)
                offset_val = rng.randint(0, 20)
            else:
                ball_count = rng.randint(1, 9999)
                modulus = rng.randint(1, 999)
                mul_factor = rng.randint(1, 999)
                offset_val = rng.randint(0, 999)
            items.append((ball_count, mul_factor, offset_val, modulus))
        return format_cases(items)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive = []
    for ball_count in range(1, 6):
        for mul_factor in range(1, 5):
            for offset_val in range(0, 4):
                for modulus in range(1, 5):
                    exhaustive.append((ball_count, mul_factor, offset_val, modulus))
    for chunk_idx in range(4):
        start = chunk_idx * 80
        suite.add("07_exhaustive", f"space_{chunk_idx}", format_cases(exhaustive[start:start + 80]))

    max_input_cases = [(9999, 999, 999, 999) for _ in range(999)]
    suite.add("08_max_input", "max_bytes", format_cases(max_input_cases))

    max_output_cases = [(9998, 999, 998, 999) for _ in range(999)]
    suite.add("09_max_output", "max_ans_bytes", format_cases(max_output_cases))

    blank_text = "\n\n3\n\n3\n1 0 10\n\n4\n2 1 10\n\n5\n3 2 11\n\n"
    suite.add("10_format", "blank_lines", blank_text, raw=True)
    spaced_text = "  2  \n   3  \n  1   0   10  \n  4  \n  2   1   10  \n"
    suite.add("10_format", "extra_spaces", spaced_text, raw=True)
    crlf_text = "3\r\n3\r\n1 0 10\r\n4\r\n2 1 10\r\n7\r\n5 4 9\r\n"
    suite.add("10_format", "crlf_lines", crlf_text, raw=True)

    mixed_state = []
    for i in range(100):
        if i % 4 == 0:
            mixed_state.append((1, 1, 0, 1))
        elif i % 4 == 1:
            mixed_state.append((9999, 998, 997, 999))
        elif i % 4 == 2:
            mixed_state.append((2, 999, 998, 999))
        else:
            mixed_state.append((1000, 17, 5, 997))
    suite.add("11_state", "mixed_reset", format_cases(mixed_state))
    suite.add("11_state", "identical_repeat", format_cases([(777, 13, 29, 997) for _ in range(200)]))

    suite.add("12_numeric", "max_combos", format_cases([
        (9999, 999, 998, 999),
        (9998, 999, 998, 999),
        (9999, 998, 999, 999),
        (9998, 998, 999, 999),
        (9999, 999, 999, 1),
    ]))
    high_period = []
    for modulus in (999, 998, 997, 996, 995):
        for offset in (0, 1, modulus - 1, modulus):
            high_period.append((9998, modulus // 2, offset, modulus))
    suite.add("12_numeric", "half_modulus_step", format_cases(high_period))

    long_run_fixed = [(9999, 998, 997, 999) for _ in range(999)]
    suite.add("13_long_run", "full_period_999", format_cases(long_run_fixed))
    long_run_varied = []
    for i in range(999):
        modulus = 999 - (i % 50)
        mul_factor = modulus - 1
        while math.gcd(mul_factor, modulus) != 1 and mul_factor > 1:
            mul_factor -= 1
        long_run_varied.append((9999 - (i % 2), mul_factor, (i * 37) % 1000, modulus))
    suite.add("13_long_run", "varied_coprime_999", format_cases(long_run_varied))

    extreme_cases = [(9999 if i % 2 == 0 else 9998, 997, 999, 999) for i in range(999)]
    suite.add("14_extreme", "combined_max", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_nl", "2\n3\n1 0 10\n4\n2 1 10", expected="2\n10\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n0003\n001 000 010\n0004\n002 001 010\n0005\n0007 0002 0013\n", raw=True)
    suite.add("15_envelope", "tabs_crlf_trailing", "2\t \r\n\r\n3\t\r\n1\t0\t10  \r\n4\t\r\n2\t1\t10\t", expected="2\n10\n", raw=True)

    suite.skip("16_recursion", "PLAYSIGN generates flat modular sequences with no graph, tree, or recursive state")
    suite.skip("17_memory", "PLAYSIGN bounds c < 1000 so counting uses a fixed 1005-element static array")
    suite.skip("18_precision", "PLAYSIGN uses only exact non-negative integers with no floating-point arithmetic")
    suite.skip("19_collision", "PLAYSIGN maps residues directly to array indices 0..c-1 with no hash container")

    suite.add("20_heuristic_trap", "even_and_alternating", format_cases([
        (4, 2, 1, 10),
        (6, 1, 0, 10),
        (4, 3, 1, 10),
        (5, 2, 1, 10),
        (8, 3, 2, 13),
        (10, 7, 5, 19),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
