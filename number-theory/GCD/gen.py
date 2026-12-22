#!/usr/bin/env python3
from collections import Counter
import itertools
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_DIGITS = 250
CASE_COUNT_MAX = 2000
MAX_INPUT_BYTES = CASE_COUNT_MAX * (MAX_DIGITS + 1)
MAX_OUTPUT_BYTES = CASE_COUNT_MAX * (MAX_DIGITS + 1)

SAMPLE_INPUT = "21\n3\n"
SAMPLE_OUTPUT = "3\n3\n"


def brute_perm_gcd(digits_str):
    divisor = 0
    for perm in set(itertools.permutations(digits_str)):
        val = int("".join(perm))
        divisor = math.gcd(divisor, val)
    return divisor


def concrete_perm_gcd(digits_str):
    counts = Counter(digits_str)
    distinct = sorted(counts.keys())
    if len(distinct) == 1:
        return int(digits_str)
    if len(digits_str) <= 6:
        return brute_perm_gcd(digits_str)
    divisor = int(digits_str)
    for first_digit in distinct:
        for second_digit in distinct:
            if first_digit == second_digit:
                continue
            counts[first_digit] -= 1
            counts[second_digit] -= 1
            prefix = "".join(d * counts[d] for d in distinct if counts[d] > 0)
            perm_one = int(prefix + first_digit + second_digit)
            perm_two = int(prefix + second_digit + first_digit)
            divisor = math.gcd(divisor, math.gcd(perm_one, perm_two))
            counts[first_digit] += 1
            counts[second_digit] += 1
    return divisor


def oracle(text):
    lines = []
    for token in text.split():
        if not token:
            continue
        lines.append(str(concrete_perm_gcd(token)))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert concrete_perm_gcd("21") == 3
    assert concrete_perm_gcd("3") == 3
    assert concrete_perm_gcd("9999999990") == 81
    assert concrete_perm_gcd("999999990") == 9
    assert concrete_perm_gcd("13") == 1
    assert concrete_perm_gcd("24") == 6
    assert concrete_perm_gcd("135") == 9
    assert concrete_perm_gcd("369369369") == 27
    assert concrete_perm_gcd("6666666660") == 54
    assert concrete_perm_gcd("7777777770") == 63
    assert concrete_perm_gcd("8888888880") == 72
    assert concrete_perm_gcd("5555555550") == 45
    assert concrete_perm_gcd("1" * 250) == int("1" * 250)
    assert concrete_perm_gcd("9" * 249 + "0") == 27
    assert concrete_perm_gcd("8" * 249 + "0") == 24
    assert oracle("0\n000\n022\n0033\n0012\n") == "0\n0\n2\n3\n3\n"
    assert oracle("009\n001\n0999999999\n") == "9\n1\n81\n"
    for num in range(1, 2000):
        s = str(num)
        first = int(s[0])
        diff = 0
        for ch in s:
            diff = math.gcd(diff, abs(int(ch) - first))
        expected = num if diff == 0 else math.gcd(num, 9 * diff)
        assert concrete_perm_gcd(s) == expected, (num, expected)
    for num in (100001, 123456, 246802, 147147, 999990, 909090):
        assert concrete_perm_gcd(str(num)) == brute_perm_gcd(str(num)), num


def random_number(rng, length):
    mode = rng.randrange(5)
    if mode == 0:
        digit = rng.choice("123456789")
        return digit * length
    if mode == 1:
        digits = rng.choice(["09", "19", "08", "07", "06", "05", "04", "03", "02", "147", "258", "369"])
        first = rng.choice([d for d in digits if d != "0"])
        return first + "".join(rng.choice(digits) for _ in range(length - 1))
    if mode == 2:
        step = rng.randrange(1, 5)
        start = rng.randrange(0, 10 - step)
        pool = [str(d) for d in range(start, 10, step)]
        nonzero = [d for d in pool if d != "0"]
        return rng.choice(nonzero) + "".join(rng.choice(pool) for _ in range(length - 1))
    return rng.choice("123456789") + "".join(rng.choice("0123456789") for _ in range(length - 1))


def make_random_block(rng, per_seed):
    values = []
    for idx in range(per_seed):
        if idx < 20:
            length = rng.randint(1, 6)
        elif idx < 60:
            length = rng.randint(7, 25)
        elif idx < 120:
            length = rng.randint(26, 120)
        else:
            length = rng.randint(121, MAX_DIGITS)
        values.append(random_number(rng, length))
    return "\n".join(values) + "\n"


def make_exhaustive():
    return [
        ("1_to_99", "\n".join(str(v) for v in range(1, 100)) + "\n"),
        ("100_to_999", "\n".join(str(v) for v in range(100, 1000)) + "\n"),
    ]


def build_suite():
    verify_oracle()
    suite = Suite(
        "GCD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_digits", "\n".join(str(d) for d in range(1, 10)) + "\n")
    suite.add("02_tiny", "two_digits_zeros", "\n".join(str(d * 10) for d in range(1, 10)) + "\n")
    suite.add("02_tiny", "two_digits_equal", "\n".join(str(d * 11) for d in range(1, 10)) + "\n")

    boundary_nums = [
        "1",
        "9",
        "10",
        "11",
        "99",
        "100",
        "999",
        "1" + "0" * (MAX_DIGITS - 1),
        "9" * MAX_DIGITS,
        "9" * (MAX_DIGITS - 1) + "0",
        "1" * (MAX_DIGITS - 1) + "0",
        "1" * MAX_DIGITS,
        "8" * (MAX_DIGITS - 1) + "9",
        "9" * (MAX_DIGITS - 1) + "8",
        "1" + "0" * (MAX_DIGITS - 2) + "9",
        "2" + "0" * (MAX_DIGITS - 2) + "8",
    ]
    suite.add("03_boundary", "limits", "\n".join(boundary_nums) + "\n")
    suite.add("03_boundary", "len_249_250", "\n".join([
        "3" * 249,
        "3" * 250,
        "7" * 248 + "0",
        "7" * 249 + "0",
        "4" * 248 + "8",
        "4" * 249 + "8",
    ]) + "\n")

    structured_nums = [
        "1234567890" * 25,
        "9876543210" * 25,
        "1010101010" * 25,
        "9090909090" * 25,
        "24680" * 50,
        "13579" * 50,
        "147" * 83 + "1",
        "258" * 83 + "2",
        "369" * 83 + "3",
        "5050" * 62 + "50",
        "6060" * 62 + "60",
        "7070" * 62 + "70",
        "8080" * 62 + "80",
        "11223344556677889900",
        "1111111111" * 25,
        "2222222222" * 25,
        "3333333333" * 25,
        "4444444444" * 25,
        "5555555555" * 25,
        "6666666666" * 25,
        "7777777777" * 25,
        "8888888888" * 25,
        "9999999999" * 25,
    ]
    suite.add("04_structured", "patterns", "\n".join(structured_nums) + "\n")

    adv_nums = []
    for digit in range(1, 10):
        for count in range(1, 20):
            s = str(digit) * count + "0"
            adv_nums.append(s)
        adv_nums.append(str(digit) * 249 + "0")
        adv_nums.append(str(digit) * 240 + "0" * 10)
    for base_step in range(1, 10):
        for start in range(10):
            if start + base_step <= 9:
                a = str(start)
                b = str(start + base_step)
                lead = b if start == 0 else a
                adv_nums.append(lead + (a + b) * 9 + a)
                adv_nums.append(lead + (b + a) * 18)
                adv_nums.append(b * 9 + a)
                adv_nums.append(b * 27 + a)
                adv_nums.append(b * 249 + a)
    suite.add("05_adversarial", "mod_81_families", "\n".join(adv_nums) + "\n")

    suite.random_cases(make_random_block, seeds=40, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    max_in_lines = []
    for idx in range(CASE_COUNT_MAX):
        d1 = str((idx % 9) + 1)
        d2 = str(((idx // 9) % 10))
        line = d1 + (d1 + d2) * 124 + d1
        max_in_lines.append(line)
    suite.add("08_max_input", "two_thousand_250d", "\n".join(max_in_lines) + "\n")

    max_out_lines = [str((idx % 9) + 1) * MAX_DIGITS for idx in range(CASE_COUNT_MAX)]
    suite.add("09_max_output", "two_thousand_equal_250d", "\n".join(max_out_lines) + "\n")

    suite.add("10_format", "blank_lines_spaces", "\n\n  21  \n\n\t3\t\n   \n9999999990  \n\n", raw=True)
    suite.add("10_format", "crlf_lines", "21\r\n3\r\n9999999990\r\n369369369\r\n1111111111\r\n", raw=True)

    state_lines = []
    for _ in range(50):
        state_lines.extend(["9" * 250, "9" * 249 + "0", "3", "21", "1" * 250, "1234567890" * 25])
    suite.add("11_state", "alternating_equal_and_mixed", "\n".join(state_lines) + "\n")

    numeric_lines = [
        "1" * 250,
        "9" * 250,
        "9" * 27 + "0",
        "9" * 81 + "0",
        "9" * 243 + "0",
        "9" * 249 + "0",
        "8" * 243 + "0",
        "7" * 243 + "0",
        "6" * 243 + "0",
        "5" * 243 + "0",
        "4" * 243 + "0",
        "3" * 243 + "0",
        "2" * 243 + "0",
        "1" * 243 + "0",
        "369" * 9,
        "369" * 27,
        "369" * 81,
        "147" * 9,
        "147" * 27,
        "258" * 9,
        "258" * 27,
        "1" + "0" * 249,
        "2" + "0" * 249,
        "5" + "0" * 249,
        "9" + "0" * 249,
        str(2 ** 63),
        str(2 ** 64),
        str(10 ** 18),
        str(10 ** 100 - 1),
        str(10 ** 249),
    ]
    suite.add("12_numeric", "large_mod_and_powers", "\n".join(numeric_lines) + "\n")

    long_run_lines = []
    for idx in range(CASE_COUNT_MAX):
        prefix = str((idx % 9) + 1)
        body = "".join(str((idx + j) % 10) for j in range(MAX_DIGITS - 1))
        long_run_lines.append(prefix + body)
    suite.add("13_long_run", "worst_distinct_2000x250d", "\n".join(long_run_lines) + "\n")

    extreme_lines = []
    for idx in range(CASE_COUNT_MAX):
        if idx % 2 == 0:
            extreme_lines.append(str((idx % 9) + 1) * MAX_DIGITS)
        else:
            d = (idx % 9) + 1
            extreme_lines.append(str(d) * (MAX_DIGITS - 1) + "0")
    suite.add("14_extreme", "mixed_equal_and_zero_2000x250d", "\n".join(extreme_lines) + "\n")

    suite.add("15_envelope", "no_trailing_newline", "21\n3\n9999999990", expected="3\n3\n81\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0\n000\n022\n0033\n00012\n0000000009\n0999999999\n009999999990\n", raw=True)
    suite.add("15_envelope", "tabs_crlf_blanks", "\t 21 \r\n\r\n  \t \r\n007\t\r\n369369369   \r\n", raw=True)
    suite.add("15_envelope", "huge_single_token_500d", "9" * 499 + "0\n")
    suite.add("15_envelope", "chunk_boundary_span", ("1" * 249 + "0\n") * 1050 + "9" * 250)

    suite.skip("16_recursion", "Each input line is an independent integer under 10^250 solved iteratively with no recursive structure.")
    suite.skip("17_memory", "Each input integer has at most 250 decimal digits and needs only a tiny token buffer with no large table.")
    suite.skip("18_precision", "All inputs and outputs are exact decimal integers with no floating-point values, rounding, or tolerances.")
    suite.skip("19_collision", "No hash container or key lookup is used; digits are scanned directly by index and a 10-bit integer mask.")

    traps = [
        "13",
        "15",
        "17",
        "19",
        "24",
        "26",
        "28",
        "35",
        "37",
        "39",
        "46",
        "48",
        "57",
        "59",
        "68",
        "79",
        "135",
        "246",
        "9999999990",
        "999999990",
        "8888888880",
        "888888880",
        "7777777770",
        "777777770",
        "6666666660",
        "666666660",
        "5555555550",
        "555555550",
        "4444444440",
        "444444440",
        "3333333330",
        "333333330",
        "2222222220",
        "222222220",
        "1111111110",
        "111111110",
        "369369369",
        "369369",
        "147147147",
        "147147",
        "258258258",
        "258258",
        "10",
        "20",
        "30",
        "90",
        "111111111",
        "999999999",
    ]
    suite.add("20_heuristic_trap", "digit_sum_and_leading_zero", "\n".join(traps) + "\n")

    suite.write()


if __name__ == "__main__":
    build_suite()
