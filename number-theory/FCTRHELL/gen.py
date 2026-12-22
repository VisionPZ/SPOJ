#!/usr/bin/env python3
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_T = 1999
MAX_N_DIGITS = 1000
MAX_B_DIGITS = 9
MAX_E_DIGITS = 9
MAX_INPUT_BYTES = len(f"{MAX_T}\n") + MAX_T * (MAX_N_DIGITS + 1 + MAX_B_DIGITS + 1 + MAX_E_DIGITS + 1)
MAX_OUTPUT_BYTES = MAX_T * (MAX_N_DIGITS + 1)
MAX_B = 999999999
MAX_E = 999999999


def factor_trial(base_val, exp_ten):
    counts = {}
    if exp_ten > 0:
        counts[2] = exp_ten
        counts[5] = exp_ten
    rem = base_val
    divisor = 2
    while divisor * divisor <= rem:
        if rem % divisor == 0:
            power = 0
            while rem % divisor == 0:
                rem //= divisor
                power += 1
            counts[divisor] = counts.get(divisor, 0) + power
        divisor += 1 if divisor == 2 else 2
    if rem > 1:
        counts[rem] = counts.get(rem, 0) + 1
    return counts


def vp_repeated_div(n_val, prime):
    total = 0
    cur = n_val
    while cur >= prime:
        cur //= prime
        total += cur
    return total


def solve_one(n_val, base_val, exp_ten):
    factors = factor_trial(base_val, exp_ten)
    best = None
    for prime, exp_val in factors.items():
        val = vp_repeated_div(n_val, prime) // exp_val
        if best is None or val < best:
            best = val
    return 0 if best is None else best


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out = []
    pos = 1
    for _ in range(case_count):
        n_val = int(tokens[pos])
        base_val = int(tokens[pos + 1])
        exp_ten = int(tokens[pos + 2])
        pos += 3
        out.append(str(solve_one(n_val, base_val, exp_ten)))
    return "\n".join(out) + "\n"


def format_cases(rows, sep="\n", line_end="\n", trailing=True):
    lines = [str(len(rows))]
    for n_val, base_val, exp_ten in rows:
        lines.append(f"{n_val}{sep}{base_val}{sep}{exp_ten}")
    body = line_end.join(lines)
    return body + (line_end if trailing else "")


def check_oracle():
    assert solve_one(19, 9, 0) == 4
    assert solve_one(43, 2, 1) == 9
    assert solve_one(10000, 100, 10) == 208
    for n_val in (1, 2, 5, 10, 17, 25, 30):
        fact = math.factorial(n_val)
        for base_val, exp_ten in ((2, 0), (3, 0), (1, 1), (4, 1), (6, 0), (12, 2), (25, 0)):
            radix = base_val * (10 ** exp_ten)
            expected = 0
            rem = fact
            while rem % radix == 0:
                rem //= radix
                expected += 1
            assert solve_one(n_val, base_val, exp_ten) == expected


def random_n(rng):
    digits = rng.randint(1, MAX_N_DIGITS)
    if digits == 1:
        return rng.randint(1, 9)
    low = 10 ** (digits - 1)
    high = 10 ** digits - 1
    return rng.randint(low, high)


def make_random_block(rng, per_seed):
    rows = []
    for _ in range(per_seed):
        n_val = random_n(rng)
        mode = rng.randrange(10)
        if mode == 0:
            base_val = rng.choice([1, 2, 3, 5, 7, 10, 12, 20, 25, 30, 64, 100])
            exp_ten = rng.randint(0, 5)
            if base_val == 1 and exp_ten == 0:
                exp_ten = 1
        elif mode == 1:
            base_val = rng.randint(1, 1000)
            exp_ten = rng.randint(0, MAX_E)
        else:
            base_val = rng.randint(1, MAX_B)
            exp_ten = rng.randint(0, MAX_E)
        if base_val == 1 and exp_ten == 0:
            exp_ten = 1
        rows.append((n_val, base_val, exp_ten))
    return format_cases(rows)


def main():
    check_oracle()
    suite = Suite(
        "FCTRHELL",
        oracle,
        pathlib.Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = "3\n19 9 0\n43 2 1\n10000 100 10\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "min_single_n1", format_cases([(1, 2, 0)]))
    suite.add("02_tiny", "min_base_10", format_cases([(1, 1, 1), (4, 1, 1), (5, 1, 1), (9, 1, 1), (10, 1, 1)]))
    suite.add("02_tiny", "small_mix", format_cases([
        (1, 999999999, 999999999),
        (2, 2, 0),
        (2, 3, 0),
        (3, 2, 0),
        (3, 3, 0),
        (4, 2, 0),
        (4, 4, 0),
        (5, 2, 1),
        (6, 6, 0),
        (7, 7, 0),
        (10, 1, 2),
    ]))

    big_n = 10 ** 1000 - 1
    suite.add("03_boundary", "extremes", format_cases([
        (1, 2, 0),
        (1, 1, 1),
        (1, 1, MAX_E),
        (1, MAX_B, 0),
        (1, MAX_B, MAX_E),
        (big_n, 2, 0),
        (big_n, 1, 1),
        (big_n, 1, MAX_E),
        (big_n, MAX_B, 0),
        (big_n, MAX_B, MAX_E),
        (10 ** 18 - 1, 2, 0),
        (10 ** 18, 2, 0),
        (10 ** 18 + 1, 2, 0),
        (10 ** 18 - 1, 5, 0),
        (10 ** 18, 5, 0),
        (10 ** 18 + 1, 5, 0),
        (10 ** 18 - 1, 999999937, 0),
        (10 ** 18, 999999937, 0),
        (10 ** 18 + 1, 999999937, 0),
        (999999936, 999999937, 0),
        (999999937, 999999937, 0),
        (999999938, 999999937, 0),
        (31606, 31607, 0),
        (31607, 31607, 0),
        (31608, 31607, 0),
        (10 ** 999, 2, 0),
        (10 ** 999, 5, 0),
        (10 ** 999, 3, 0),
        (10 ** 999, 999999937, 0),
    ]))
    suite.add("03_boundary", "power_of_prime_bases", format_cases([
        (big_n, 2 ** 29, 0),
        (big_n, 3 ** 18, 0),
        (big_n, 5 ** 12, 0),
        (big_n, 7 ** 10, 0),
        (big_n, 11 ** 8, 0),
        (big_n, 13 ** 7, 0),
        (big_n, 31607 * 31607, 0),
        (big_n, 31607 * 31627, 0),
        (big_n, 999999937, 0),
        (big_n, 999999929, 0),
        (big_n, 999999893, 0),
    ]))
    near_pow10 = []
    for k in (9, 10, 27, 99, 100, 999):
        near_pow10.append((10 ** k - 1, 2, 0))
        near_pow10.append((10 ** k, 5, 0))
        near_pow10.append((10 ** k + 1, 94873, 0))
    suite.add("03_boundary", "near_pow10_lengths", format_cases(near_pow10))

    structured = []
    for k in (1, 2, 5, 9, 10, 17, 18, 19, 50, 100, 500, 999):
        structured.append((10 ** k, 2, 0))
        structured.append((10 ** k - 1, 5, 0))
        structured.append((10 ** k, 1, k))
    for p_val in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31):
        structured.append((10 ** 200 - 1, p_val, 0))
    structured.append((10 ** 500, 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23, 0))
    structured.append((10 ** 500, 3 * 7 * 11 * 13 * 17 * 19 * 23 * 29, 1))
    suite.add("04_structured", "powers_and_primorials", format_cases(structured))

    sorted_rows = [(10 ** k, 100 + k, k) for k in range(1, 200)]
    suite.add("04_structured", "ascending_n", format_cases(sorted_rows))
    suite.add("04_structured", "descending_n", format_cases(list(reversed(sorted_rows))))
    same_n_rows = [(10 ** 300 - 1, 2 + idx * 3, idx % 7) for idx in range(100)]
    suite.add("04_structured", "constant_n_sweep_base", format_cases(same_n_rows))

    adversarial = [
        (big_n, 94873, 0),
        (big_n - 1, 94873, 0),
        (big_n, 94889, 0),
        (big_n, 65537, 0),
        (big_n, 65521, 0),
        (big_n, 46349, 0),
        (big_n, 31607 * 31627, 0),
        (big_n, 3 * 7 * 11 * 13 * 17 * 19 * 23 * 29, 1),
        (big_n, 999999937, 249999984),
        (big_n, 999999937, 249999985),
        (big_n, 999999937, 249999983),
        (big_n, (2 ** 22) * 23, 0),
        (big_n, (2 ** 12) * (3 ** 6) * 13, 0),
        (big_n, (2 ** 4) * (3 ** 2) * 5, 0),
        (big_n, (2 ** 10) * (3 ** 5) * 11, 0),
        (big_n, 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 * 23, 0),
        (big_n, 20, 0),
        (big_n, 80, 0),
        (big_n, 1, MAX_E),
    ]
    for exp_val in range(1, 30):
        adversarial.append((big_n, 94873, exp_val * 1000))
    suite.add("05_adversarial", "worst_bases_and_ties", format_cases(adversarial))
    sq_primes = [31607, 31601, 31583, 31573, 31567, 31547, 31543, 31541, 31531, 31517]
    suite.add("05_adversarial", "large_prime_squares", format_cases([
        (big_n - idx, p_val * p_val, 0) for idx, p_val in enumerate(sq_primes)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        rows = []
        for n_val in range(1, 7):
            for base_val in range(1, 7):
                for exp_ten in range(0, 2):
                    if base_val == 1 and exp_ten == 0:
                        continue
                    rows.append((n_val, base_val, exp_ten))
        yield "small_grid_1_to_6", format_cases(rows)
        rows2 = []
        for n_val in (7, 8, 9, 10, 12, 15, 20, 25):
            for base_val in (1, 2, 3, 4, 5, 6, 8, 9, 10, 12):
                exp_ten = 1 if base_val == 1 else (0 if (n_val + base_val) % 2 == 0 else 1)
                rows2.append((n_val, base_val, exp_ten))
        yield "medium_grid", format_cases(rows2)

    suite.exhaustive_cases(make_exhaustive)

    max_in_rows = []
    for idx in range(MAX_T):
        n_val = big_n - idx
        base_val = 999999937 if idx % 3 == 0 else (999999999 - (idx % 1000))
        exp_ten = MAX_E - (idx % 1000)
        max_in_rows.append((n_val, base_val, exp_ten))
    suite.add("08_max_input", "full_1999_max_tokens", format_cases(max_in_rows))

    max_out_rows = [(big_n - idx, 2, 0) for idx in range(MAX_T)]
    suite.add("09_max_output", "full_1999_base2", format_cases(max_out_rows))

    fmt_text = (
        "\n  4 \n\n"
        "  19   9   0  \n\n"
        "43\t2\t1\n"
        "   10000    100    10   \n"
        "19 9 0\n\n"
    )
    suite.add("10_format", "blanks_and_spaces", fmt_text, raw=True)

    state_rows = []
    cycle = [
        (1, 2, 0),
        (big_n, 2, 0),
        (big_n, 3 * 7 * 11 * 13 * 17 * 19 * 23 * 29, 1),
        (2, 1, MAX_E),
        (10 ** 18, 999999937, 0),
        (10 ** 18 - 1, 5 ** 12, 0),
        (big_n, 1, MAX_E),
        (5, 2, 1),
    ]
    for idx in range(80):
        state_rows.append(cycle[idx % len(cycle)])
    suite.add("11_state", "mixed_state_cycles", format_cases(state_rows))

    numeric_rows = [
        (big_n, 2 ** 29, MAX_E),
        (big_n, 5 ** 12, MAX_E),
        (big_n, (2 ** 29) * 1, MAX_E),
        (big_n, 999999937, MAX_E),
        (big_n, 999999999, MAX_E),
        (10 ** 999, 2, 0),
        (10 ** 999, 3, 0),
        (10 ** 999, 5, 0),
        (10 ** 999, 7, 0),
        (10 ** 999, 94873, 0),
        (10 ** 999, 999999937, 0),
        (10 ** 999 + 1, 999999937, 0),
        (10 ** 999 - 1, 999999937, 0),
        (10 ** 18, 2 ** 29, MAX_E),
        (10 ** 18 + 1, 5 ** 12, MAX_E),
        (10 ** 19, 2, 0),
        (10 ** 19, 5, 0),
        (10 ** 27, 2 ** 29, 0),
        (10 ** 27, 5 ** 12, 0),
        (big_n, 999999937, 249999984),
        (10 ** 900, 999999937, 249999984),
        (10 ** 900, 2 ** 29, 0),
        (10 ** 900, 5 ** 12, 0),
    ]
    suite.add("12_numeric", "max_exponents_and_borrows", format_cases(numeric_rows))
    limb_rows = []
    for k in (9, 18, 27, 36, 45, 54, 90, 99, 180, 999):
        limb_rows.append((10 ** k - 1, 2, 0))
        limb_rows.append((10 ** k, 2, 0))
        limb_rows.append((10 ** k + 1, 5, 0))
    suite.add("12_numeric", "base_1e9_limb_edges", format_cases(limb_rows))

    long_worst_prime = [(big_n - idx, 94873, 0) for idx in range(MAX_T)]
    suite.add("13_long_run", "worst_limb_prime_94873", format_cases(long_worst_prime))

    long_large_prime = [(big_n - idx, 999999937, 0) for idx in range(MAX_T)]
    suite.add("13_long_run", "largest_prime_999999937", format_cases(long_large_prime))

    long_tie_prime = [(big_n - idx, 999999937, 249999984) for idx in range(MAX_T)]
    suite.add("13_long_run", "near_tie_999999937_and_5", format_cases(long_tie_prime))

    long_ten_factors = [(big_n - idx, 3 * 7 * 11 * 13 * 17 * 19 * 23 * 29, 1) for idx in range(MAX_T)]
    suite.add("13_long_run", "ten_prime_factors", format_cases(long_ten_factors))

    extreme_rows = []
    extreme_choices = [
        (big_n, MAX_B, MAX_E),
        (big_n, 2 ** 29, MAX_E),
        (big_n, 5 ** 12, MAX_E),
        (big_n, 999999937, 249999984),
        (big_n, 94873, 0),
        (big_n, 2, 0),
        (big_n, 1, MAX_E),
    ]
    for idx in range(MAX_T):
        n_base, b_val, e_val = extreme_choices[idx % len(extreme_choices)]
        extreme_rows.append((n_base - idx, b_val, e_val))
    suite.add("14_extreme", "combined_maxima_1999", format_cases(extreme_rows))

    env_crlf = (
        "0003\r\n"
        "00019\t0009\t0000\r\n"
        "0043   02   01  \r\n"
        f"00{big_n // 100}\t999999937\t000000001"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_crlf, raw=True)

    env_blanks = f"\r\n\r\n 2 \r\n\r\n {big_n} \t 02 \t 00 \r\n\r\n 00000010000   0100   0010   "
    suite.add("15_envelope", "huge_token_and_blanks", env_blanks, raw=True)

    env_zeros = "1\r\n" + ("0" * 1200) + "43\t0002\t0001"
    suite.add("15_envelope", "many_leading_zeros_no_eof_nl", env_zeros, raw=True)

    env_spaces_only = "2\n   \t  \n  19   9   0\n\t\n43 2 1\n"
    suite.add("15_envelope", "blank_tab_separators", env_spaces_only, raw=True)

    suite.skip(
        "16_recursion",
        "The algorithm is purely iterative over decimal chunks and prime factors, with zero recursion anywhere.",
    )

    mem_rows = []
    for idx in range(MAX_T):
        n_val = big_n - idx * 3
        b_val = 2 if idx % 2 == 0 else 94873
        e_val = 0
        mem_rows.append((n_val, b_val, e_val))
    suite.add("17_memory", "buffer_flush_wrap_1999", format_cases(mem_rows))

    suite.skip(
        "18_precision",
        "All inputs, intermediate big integers, and outputs are exact integers with zero floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The program uses fixed-size arrays indexed by position and contains no hash tables or hash-based containers.",
    )

    traps = [
        (25, 80, 0),
        (5 ** 5, 80, 0),
        (5 ** 20, 80, 0),
        (5 ** 50, 80, 0),
        (5 ** 100, 80, 0),
        (2 ** 10, 80, 0),
        (2 ** 100, 80, 0),
        (2 ** 200, 80, 0),
        (5 ** 10, (2 ** 22) * 23, 0),
        (23 ** 10, (2 ** 22) * 23, 0),
        (2 ** 50, (2 ** 22) * 23, 0),
        (2 ** 500, 2 ** 25 * 3, 0),
        (10 ** 500, 7 * (2 ** 10), 0),
        (10 ** 500, 13 * (2 ** 12), 0),
        (10 ** 500, 2, 100),
        (10 ** 500, 1, 100),
        (10 ** 500, 5 ** 10, 1),
        (10 ** 500, (5 ** 2) * 13, 0),
        (999999937 ** 5, 999999937, 249999984),
        (5 ** 30, 999999937, 249999984),
        (10 ** 999 - 1, 80, 0),
        (10 ** 999, 80, 0),
        (5 ** 1430, 80, 0),
        (2 ** 3320, 80, 0),
    ]
    suite.add("20_heuristic_trap", "equal_weight_and_exp_traps", format_cases(traps))

    suite.write()


if __name__ == "__main__":
    main()
