#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 100
MAX_N = 500
MAX_DIGITS = 101
MAX_INPUT_BYTES = 4 + MAX_T * (4 + MAX_N * (MAX_DIGITS + 1))
MAX_OUTPUT_BYTES = MAX_T * MAX_N * 8


def repeated_digit_sum(value):
    while value >= 10:
        total = 0
        while value > 0:
            total += value % 10
            value //= 10
        value = total
    return value


def oracle_one(num_text):
    stored = []
    pending = [num_text]
    while pending:
        current = pending.pop()
        digit_sum = 0
        for ch in current:
            digit_sum += ord(ch) - 48
        avg = digit_sum // len(current)
        avg_char = chr(48 + avg)
        left_part = []
        right_part = []
        for ch in current:
            if ord(ch) - 48 > avg:
                right_part.append(ch)
            else:
                left_part.append(ch)
        left_part.reverse()
        rearranged = "".join(left_part) + avg_char + "".join(right_part)
        odd_num = rearranged[0::2]
        eve_num = rearranged[1::2]
        if len(eve_num) < 3:
            stored.append(int(eve_num))
        else:
            pending.append(eve_num)
        if len(odd_num) < 3:
            stored.append(int(odd_num))
        else:
            pending.append(odd_num)
    alpha = repeated_digit_sum(sum(stored))
    beta = repeated_digit_sum(sum(repeated_digit_sum(item) for item in stored))
    diff = abs(alpha - beta)
    present = set(num_text)
    magic = (str(alpha) in present) and (str(beta) in present) and (str(diff) in present)
    return f"{alpha} {beta} {'yes' if magic else 'no'}"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    lines = []
    for _ in range(case_count):
        item_count = int(tokens[pos])
        pos += 1
        for _ in range(item_count):
            lines.append(oracle_one(tokens[pos]))
            pos += 1
    return "\n".join(lines) + "\n"


def format_cases(groups, line_end="\n", trailing=True):
    chunks = [f"{len(groups)}{line_end}"]
    for items in groups:
        chunks.append(f"{len(items)}{line_end}")
        for item in items:
            chunks.append(f"{item}{line_end}")
    text = "".join(chunks)
    if not trailing and text.endswith(line_end):
        text = text[:-len(line_end)]
    return text


def make_random_num(rng, min_len, max_len):
    length = rng.randint(min_len, max_len)
    first = str(rng.randint(1, 9))
    if length == 1:
        return first
    rest = "".join(str(rng.randint(0, 9)) for _ in range(length - 1))
    return first + rest


def make_pan_digital_num(rng, length):
    base = list("0123456789")
    rng.shuffle(base)
    if base[0] == "0":
        swap_idx = rng.randint(1, 9)
        base[0], base[swap_idx] = base[swap_idx], base[0]
    if length > 10:
        base.extend(str(rng.randint(0, 9)) for _ in range(length - 10))
    return "".join(base[:length])


def main():
    assert oracle_one("9874") == "5 5 no"
    assert oracle_one("10") == "1 1 yes"
    assert oracle_one("99") == "9 9 no"
    assert oracle_one("100") == "1 1 yes"

    suite = Suite(
        "SNGNM2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1\n1\n9874\n")

    suite.add("02_tiny", "min_two_digits", format_cases([["10"]]))
    suite.add("02_tiny", "small_three_digits", format_cases([["100", "101", "110", "123"]]))
    suite.add("02_tiny", "two_digit_mix", format_cases([["10", "11", "19", "20", "29", "90", "99"]]))
    suite.add("02_tiny", "four_digit_magic", format_cases([["1024", "2034", "3069", "4050", "9081"]]))

    suite.add("03_boundary", "powers_of_ten", format_cases([[
        "10", "99", "100", "999", "1000", "9999",
        "1" + "0" * 99,
        "1" + "0" * 100,
        "9" * 100,
        "9" * 101,
    ]]))
    suite.add("03_boundary", "leading_zero_internal", format_cases([[
        "10000", "100000", "9000000001", "1" + "0" * 98 + "9",
        "10" * 50 + "1", "90" * 50 + "9",
    ]]))
    suite.add("03_boundary", "single_case_max_n", format_cases([[
        str(10 + idx) for idx in range(MAX_N)
    ]]))
    suite.add("03_boundary", "max_t_min_n", format_cases([
        [str(10 + idx)] for idx in range(MAX_T)
    ]))

    suite.add("04_structured", "all_same_digits", format_cases([[
        d * length for d in "123456789" for length in (2, 3, 4, 5, 10, 50, 101)
    ]]))
    suite.add("04_structured", "ascending_descending", format_cases([[
        "1234567890" * 10 + "1",
        "9876543210" * 10 + "9",
        "123456789",
        "987654321",
        "0123456789"[1:] + "0",
    ]]))
    suite.add("04_structured", "alternating_pairs", format_cases([[
        "45" * 50 + "4",
        "54" * 50 + "5",
        "09" * 49 + "909"[::-1],
        "90" * 50 + "9",
        "18" * 50 + "1",
        "81" * 50 + "8",
    ]]))
    suite.add("04_structured", "clustered_pivots", format_cases([[
        "4" * 50 + "5" * 51,
        "5" * 50 + "4" * 51,
        "1" * 99 + "99",
        "9" * 99 + "10",
        "4" * 90 + "0" * 11,
    ]]))

    rng_adv = random.Random(20261222)
    suite.add("05_adversarial", "pivot_tie_storm", format_cases([
        ["".join(rng_adv.choice("45") for _ in range(MAX_DIGITS)) for _ in range(MAX_N)]
    ]))
    suite.add("05_adversarial", "sparse_nonzero_101", format_cases([[
        "1" + "0" * (pos - 1) + str((pos % 9) + 1) + "0" * (MAX_DIGITS - pos - 1)
        for pos in range(1, MAX_DIGITS - 1)
    ]]))
    suite.add("05_adversarial", "max_entropy_digits", format_cases([
        [make_random_num(rng_adv, MAX_DIGITS, MAX_DIGITS) for _ in range(MAX_N)]
    ]))

    def make_random_block(rng, count):
        groups = []
        remaining = count
        while remaining > 0:
            chunk = min(remaining, rng.randint(5, 25))
            items = []
            for idx in range(chunk):
                if idx % 3 == 0:
                    items.append(make_random_num(rng, 2, 12))
                elif idx % 3 == 1:
                    items.append(make_random_num(rng, 13, 60))
                else:
                    items.append(make_random_num(rng, 61, MAX_DIGITS))
            groups.append(items)
            remaining -= chunk
        return format_cases(groups)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        two_digit_all = [str(value) for value in range(10, 100)]
        yield ("all_2_digit", format_cases([two_digit_all]))
        three_low = [str(value) for value in range(100, 400)]
        yield ("three_digit_100_399", format_cases([three_low]))
        three_mid = [str(value) for value in range(400, 700)]
        yield ("three_digit_400_699", format_cases([three_mid]))
        three_high = [str(value) for value in range(700, 1000)]
        yield ("three_digit_700_999", format_cases([three_high]))

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(9001001)
    max_in_groups = [
        [make_random_num(rng_max, MAX_DIGITS, MAX_DIGITS) for _ in range(MAX_N)]
        for _ in range(MAX_T)
    ]
    suite.add("08_max_input", "full_50000x101", format_cases(max_in_groups))

    rng_out = random.Random(9002002)
    max_out_groups = [
        [make_pan_digital_num(rng_out, MAX_DIGITS) for _ in range(MAX_N)]
        for _ in range(MAX_T)
    ]
    suite.add("09_max_output", "all_yes_50000", format_cases(max_out_groups))

    suite.add("10_format", "blank_lines_and_spaces",
              "  2  \n\n  3 \n  9874  \n\n  10\n   100   \n\n  1\n  9999  \n")
    suite.add("10_format", "crlf_cases",
              format_cases([["9874", "1024"], ["999", "10001"]], line_end="\r\n"),
              raw=True,
              expected=oracle(format_cases([["9874", "1024"], ["999", "10001"]], line_end="\r\n")))
    suite.add("10_format", "repeated_identical_case",
              format_cases([["9874", "10", "55555"]] * 20))

    suite.add("11_state", "mixed_lengths_repeat",
              format_cases([
                  ["10", "99", "9874", "1" + "0" * 100, "9" * 101, "1020304050"],
                  ["9" * 101, "10", "1" + "0" * 100, "9874", "1234567890", "99"],
                  ["9874"] * 50,
                  ["102030405060708090"] * 30,
              ]))

    suite.add("12_numeric", "mod9_boundaries", format_cases([[
        "18", "27", "36", "45", "54", "63", "72", "81", "90", "99",
        "108", "999", "9999", "9" * 9, "9" * 18, "9" * 27, "9" * 81, "9" * 101,
        "1" + "0" * 8, "1" + "0" * 17, "1" + "0" * 99, "1" + "0" * 100,
    ]]))
    suite.add("12_numeric", "all_zero_suffix_lengths", format_cases([[
        str(lead) + "0" * zeros
        for lead in range(1, 10)
        for zeros in (1, 2, 3, 4, 8, 9, 50, 99, 100)
    ]]))

    rng_long = random.Random(9013013)
    long_groups = [
        [make_random_num(rng_long, MAX_DIGITS, MAX_DIGITS) for _ in range(MAX_N)]
        for _ in range(MAX_T)
    ]
    suite.add("13_long_run", "worst_entropy_50000x101", format_cases(long_groups))

    rng_ext = random.Random(9014014)
    ext_groups = [
        [make_pan_digital_num(rng_ext, MAX_DIGITS) for _ in range(MAX_N)]
        for _ in range(MAX_T)
    ]
    suite.add("14_extreme", "max_all_yes_50000x101", format_cases(ext_groups))

    suite.add("15_envelope", "no_trailing_newline",
              format_cases([["9874", "10", "1234567890"]], trailing=False),
              raw=True,
              expected=oracle(format_cases([["9874", "10", "1234567890"]], trailing=False)))
    suite.add("15_envelope", "tabs_crlf_blanks_eof",
              "\t2\r\n\r\n\t 2 \t\r\n  9874\t \r\n\r\n 10 \r\n\t1\r\n   1023456789",
              raw=True,
              expected=oracle("\t2\r\n\r\n\t 2 \t\r\n  9874\t \r\n\r\n 10 \r\n\t1\r\n   1023456789"))
    suite.add("15_envelope", "leading_zeros_token",
              format_cases([["009874", "00010", "0" + "9" * 100]]))
    suite.add("15_envelope", "huge_single_token",
              format_cases([["1234567890" * 10 + "5"]]))

    rng_rec = random.Random(9016016)
    suite.add("16_recursion", "deepest_101_digits", format_cases([
        [make_random_num(rng_rec, MAX_DIGITS, MAX_DIGITS) for _ in range(MAX_N)]
        for _ in range(2)
    ]))

    suite.add("17_memory", "multi_buffer_flushes", format_cases([
        [make_pan_digital_num(rng_rec, MAX_DIGITS) for _ in range(MAX_N)]
        for _ in range(80)
    ]))

    suite.skip(
        "18_precision",
        "statement specifies integer truncation avg = sum / digits_in_num with no floating-point values or rounding tolerances",
    )
    suite.skip(
        "19_collision",
        "statement processes each number independently using base-10 digits 0..9 with no hash containers or collision-prone keys",
    )
    suite.skip(
        "20_heuristic_trap",
        "statement specifies a deterministic digit-rearrangement procedure and exact alpha/beta definitions with no greedy choice",
    )

    suite.write()


if __name__ == "__main__":
    main()
