#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_CASES = 100
MAX_PER_CASE = 10000
MAX_DIGITS = 100
MAX_INPUT_TARGET = 4 + MAX_CASES * (6 + MAX_PER_CASE * (MAX_DIGITS + 1))
MAX_OUTPUT_TARGET = MAX_CASES * MAX_PER_CASE * 8
SUITE_TOTAL_CAP = 512 * 1024 * 1024

SAMPLE_INPUT = "1\n2\n31\n100\n"


def is_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


def classify_token(raw_token):
    normalized = raw_token.lstrip("0") or "0"
    digits_asc = "".join(sorted(normalized))
    digits_dsc = digits_asc[::-1]
    diffnum = int(digits_dsc) - int(digits_asc)
    div6 = (diffnum % 6) == 0
    div9 = (diffnum % 9) == 0
    magic = div6 and div9
    number = diffnum
    while True:
        number = sum(int(ch) for ch in str(number))
        if number <= 10:
            break
    if number == 0:
        digit_tag = "ZER"
    elif number == 1:
        digit_tag = "ONE"
    elif number % 2 == 0:
        digit_tag = "EP" if is_prime(number) else "ENP"
    else:
        digit_tag = "OP" if is_prime(number) else "ONP"
    if magic:
        return "Y" + digit_tag
    if (not div6) and (not div9):
        div_tag = "EQL"
    elif not div6:
        div_tag = "LTN"
    else:
        div_tag = "GTN"
    return "N" + digit_tag + div_tag


assert classify_token("31") == "YONP"
assert classify_token("100") == "NONPLTN"
assert classify_token("111") == "YZER"
assert classify_token("5") == "YZER"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cache = {}
    lines = []
    for _ in range(case_count):
        number_count = int(tokens[pos])
        pos += 1
        for _ in range(number_count):
            token = tokens[pos]
            pos += 1
            answer = cache.get(token)
            if answer is None:
                answer = classify_token(token)
                cache[token] = answer
            lines.append(answer)
    return ("\n".join(lines) + "\n") if lines else ""


def format_cases(cases):
    parts = [str(len(cases))]
    for numbers in cases:
        parts.append(str(len(numbers)))
        parts.extend(numbers)
    return "\n".join(parts) + "\n"


def format_repeated_case(patterns):
    chunk_lines = [patterns[idx % len(patterns)] for idx in range(MAX_PER_CASE)]
    block = f"{MAX_PER_CASE}\n" + "\n".join(chunk_lines) + "\n"
    return f"{MAX_CASES}\n" + block * MAX_CASES


def random_number(rng, min_len=1, max_len=MAX_DIGITS, alphabet="0123456789"):
    length = rng.randint(min_len, max_len)
    first_choices = [ch for ch in alphabet if ch != "0"]
    if not first_choices:
        return "1"
    first = rng.choice(first_choices)
    if length == 1:
        return first
    return first + "".join(rng.choice(alphabet) for _ in range(length - 1))


def make_random_block(rng, per_seed):
    mode = rng.randrange(4)
    cases = []
    remaining = per_seed
    case_target = rng.randint(2, 6)
    for case_idx in range(case_target):
        if case_idx == case_target - 1:
            count = remaining
        else:
            count = max(1, remaining // (case_target - case_idx))
        remaining -= count
        nums = []
        for _ in range(count):
            if mode == 0:
                nums.append(random_number(rng, 1, MAX_DIGITS))
            elif mode == 1:
                nums.append(random_number(rng, 1, 6))
            elif mode == 2:
                pair = rng.sample("0123456789", 2)
                if pair == ["0"]:
                    pair = ["0", "1"]
                nums.append(random_number(rng, 1, MAX_DIGITS, "".join(pair)))
            else:
                digit = rng.choice("123456789")
                if rng.randrange(3) == 0:
                    nums.append(digit * rng.randint(1, MAX_DIGITS))
                else:
                    nums.append(random_number(rng, 80, MAX_DIGITS))
        cases.append(nums)
    return format_cases(cases)


def build_exhaustive():
    return [("all_1_to_999", format_cases([[str(val) for val in range(1, 1000)]]))]


def build_buffer_straddle():
    line_len = MAX_DIGITS + 1
    target_pos = 1 << 20
    header_prefix = "1\n10000\n"
    nums = []
    cur_len = len(header_prefix)
    idx = 0
    while idx < 10000:
        if target_pos - 40 <= cur_len <= target_pos + 40:
            if idx % 3 == 0:
                val = "1" + "5" * 98 + "8"
            elif idx % 3 == 1:
                val = "2" + "4" * 98 + "6"
            else:
                val = "7" * 100
        elif idx == 5000:
            val = "9" * 100
        else:
            val = ("1" if idx % 2 == 0 else "2") + str(idx % 10) * 98 + ("0" if idx % 3 == 0 else "8")
        nums.append(val)
        cur_len += len(val) + 1
        idx += 1
    return format_cases([nums])


def build_sse2_boundaries():
    nums = []
    for length in range(1, MAX_DIGITS + 1):
        for base, other in (("5", "4"), ("5", "7"), ("5", "5"), ("9", "0"), ("1", "8")):
            if length == 1:
                nums.append(base)
                continue
            nums.append(base * length)
            for pos in (0, 1, length // 2, length - 2, length - 1):
                if pos == 0 and other == "0":
                    continue
                chars = [base] * length
                chars[pos] = other
                nums.append("".join(chars))
    for edge_len in (15, 16, 17, 18, 31, 32, 33, 47, 48, 49, 63, 64, 65, 99, 100):
        for pos in range(edge_len):
            chars = ["4"] * edge_len
            chars[pos] = "9"
            nums.append("".join(chars))
    chunks = [nums[start : start + 5000] for start in range(0, len(nums), 5000)]
    return format_cases(chunks)


def build_all_pairs():
    nums = []
    for low_d in range(10):
        for high_d in range(low_d, 10):
            if high_d == 0:
                continue
            if low_d == high_d:
                nums.append(str(high_d))
                nums.append(str(high_d) * MAX_DIGITS)
            else:
                nums.append(f"{high_d}{low_d}")
                nums.append(f"{high_d}" + f"{low_d}" * (MAX_DIGITS - 1))
                nums.append(f"{high_d}" * (MAX_DIGITS - 1) + f"{low_d}")
                if low_d != 0:
                    nums.append(f"{low_d}{high_d}")
                    nums.append(f"{low_d}" + f"{high_d}" * (MAX_DIGITS - 1))
                    nums.append(f"{low_d}" * (MAX_DIGITS - 1) + f"{high_d}")
    return format_cases([nums])


def main():
    suite = Suite(
        "SNGDIV69",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_total_bytes=SUITE_TOTAL_CAP,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_cases", "0\n", expected="", raw=True)
    suite.add("02_tiny", "zero_n", "1\n0\n")
    suite.add("02_tiny", "single_digits", format_cases([[str(val) for val in range(1, 10)]]))
    suite.add("02_tiny", "two_digits_tiny", format_cases([["10", "11", "12", "13", "19", "20", "22", "31", "90", "99"]]))

    suite.add(
        "03_boundary",
        "min_max_values",
        format_cases([["1", "9", "10", "9" * MAX_DIGITS, "1" + "0" * (MAX_DIGITS - 1), "1" + "0" * (MAX_DIGITS - 2) + "1", "1" + "0" * (MAX_DIGITS - 2) + "2"]]),
    )
    powers = []
    for exp in range(1, MAX_DIGITS):
        base_val = 10 ** exp
        powers.append(str(base_val - 1))
        powers.append(str(base_val))
        powers.append(str(base_val + 1))
    suite.add("03_boundary", "powers_of_ten", format_cases([powers]))
    suite.add("03_boundary", "max_n_single_case", format_cases([[str(10 + idx % 89) for idx in range(MAX_PER_CASE)]]))
    suite.add("03_boundary", "max_t_single_item", format_cases([[str(1 + idx % 99)] for idx in range(MAX_CASES)]))
    suite.add("03_boundary", "buffer_straddle", build_buffer_straddle())

    all_equal = [str(digit) * length for digit in range(1, 10) for length in range(1, MAX_DIGITS + 1)]
    suite.add("04_structured", "all_equal_digits", format_cases([all_equal]))
    asc_desc = [
        "123456789",
        "987654321",
        "1234567890" * 10,
        "9876543210" * 10,
        "1234567890" * 9 + "123456789",
        "876543210" * 11 + "8",
        "13579" * 20,
        "2468" * 25,
    ]
    suite.add("04_structured", "ascending_descending", format_cases([asc_desc]))
    alternating = [
        "12" * 50,
        "24" * 50,
        "19" * 50,
        "28" * 50,
        "10" * 50,
        "90" * 50,
        "35" * 50,
        "47" * 50,
    ]
    suite.add("04_structured", "alternating_patterns", format_cases([alternating]))
    suite.add("04_structured", "all_min_max_pairs", build_all_pairs())

    suite.add("05_adversarial", "sse2_boundaries", build_sse2_boundaries())
    late_wide = [
        "5" * 99 + "4",
        "5" * 99 + "6",
        "5" * 99 + "0",
        "5" * 99 + "9",
        "1" + "0" * 98 + "9",
        "9" + "0" * 98 + "8",
        "9" + "8" * 98 + "1",
        "2" * 99 + "7",
    ]
    suite.add("05_adversarial", "late_widening", format_cases([late_wide]))
    suite.add(
        "05_adversarial",
        "monotone_runs",
        format_cases([["9876543210" * 10, "8765432109" * 10, "10" + "9" * 98, "90" + "5" * 98] * 500]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive)

    suite.add("08_max_input", "all_nines_max", format_repeated_case(["9" * MAX_DIGITS]))
    suite.add("09_max_output", "all_odd_max", format_repeated_case(["10"]))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "2\n\n  3  \n  31   \n\n 100\n   111\t\n\n2\n  12 24 \n",
    )
    crlf_in = "2\r\n3\r\n31\r\n100\r\n777\r\n2\r\n12\t\r\n88\r\n"
    suite.add("10_format", "crlf_and_tabs", crlf_in, expected=oracle(crlf_in), raw=True)

    suite.add("11_state", "repeated_blocks", format_cases([["111", "31", "100"] for _ in range(100)]))
    suite.add(
        "11_state",
        "mixed_transitions",
        format_cases([["1", "9" * 100, "10", "2" * 100, "1" + "0" * 99, "1" + "8" * 99, "31", "100"] * 50]),
    )

    big_nums = [
        str((1 << 63) - 1),
        str(1 << 63),
        str((1 << 64) - 1),
        str(1 << 64),
        str((1 << 128) - 1),
        str(1 << 128),
        str((1 << 256) - 1),
        str(1 << 332),
        str((10 ** 100) - 1),
        str((10 ** 100) - 2),
        str((10 ** 100) - 9),
    ]
    suite.add("12_numeric", "power_of_two_and_ten", format_cases([big_nums]))
    all_pair_cases = ["1" + str(val) for val in range(10, 99, 7)]
    suite.add("12_numeric", "min_max_pair_sweep", format_cases([all_pair_cases, ["12345", "9876543210"]]))

    suite.add("13_long_run", "repeated_max_mix", format_repeated_case(["9876543210" * 10]))
    suite.add(
        "14_extreme",
        "combined_max_in_and_out",
        format_repeated_case([
            "1" + "5" * 98 + "8",
            "2" + "4" * 98 + "9",
            "10" + "7" * 98,
            "8" * 99 + "1",
        ]),
    )

    no_nl = "1\n3\n31\n100\n55"
    suite.add("15_envelope", "no_trailing_newline", no_nl, expected=oracle(no_nl), raw=True)
    lead_zeros = "0001\n000012\n00000000031\n000100\n0000005\n"
    lead_in = "1\t\r\n  5 \t\r\n" + lead_zeros
    suite.add("15_envelope", "leading_zeros_and_tabs", lead_in, expected=oracle(lead_in), raw=True)
    huge_zero = "1\n2\n" + ("0" * 1050000) + "12\n" + ("0" * 2000) + "31"
    suite.add("15_envelope", "huge_leading_zero_run", huge_zero, expected="NONPLTN\nYONP\n", raw=True)
    blank_sep = "\n  \t \n1\n\n  3\n\t\r\n44\n   \n19\r\n\t\n28\n  \n"
    suite.add("15_envelope", "blank_only_separators", blank_sep, expected=oracle(blank_sep), raw=True)

    suite.skip(
        "16_recursion",
        "Problem evaluates each integer independently by digit min and max with no recursive calls, trees, or graphs in the statement.",
    )
    suite.skip(
        "17_memory",
        "Problem streams fixed constant-size input and output buffers with no variable-size tables required by the statement.",
    )
    suite.skip(
        "18_precision",
        "All inputs and operations are exact decimal integers and digit comparisons with no floating-point arithmetic or rounding in the statement.",
    )
    suite.skip(
        "19_collision",
        "Classification uses only minimum and maximum decimal digits with no hash tables, maps, or key lookups required by the statement.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Output is an exact deterministic parity and equality test on the minimum and maximum decimal digits with no greedy or heuristic choice in the statement.",
    )

    suite.write()


if __name__ == "__main__":
    main()
