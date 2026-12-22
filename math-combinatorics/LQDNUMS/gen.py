#!/usr/bin/env python3
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_sequence_length(upper_value):
    prev_char = ""
    collapsed_len = 0
    for number in range(1, upper_value + 1):
        for ch in str(number):
            if ch != prev_char:
                collapsed_len += 1
                prev_char = ch
    return collapsed_len


def dp_compressed_length(upper_value):
    if upper_value <= 0:
        return 0
    digits = tuple(int(ch) for ch in str(upper_value))
    total_pos = len(digits)

    @lru_cache(maxsize=None)
    def walk(pos, first_digit, last_digit, length_at_least_two, started, tight):
        if pos == total_pos:
            if not started:
                return (0, 0, 0)
            boundary = 1 if (length_at_least_two and last_digit == (first_digit + 1) % 10) else 0
            return (1, 0, boundary)
        limit = digits[pos] if tight else 9
        total_count = 0
        total_own = 0
        total_boundary = 0
        for digit in range(limit + 1):
            next_tight = tight and (digit == limit)
            if not started and digit == 0:
                sub_count, sub_own, sub_boundary = walk(pos + 1, 0, 0, False, False, next_tight)
                total_count += sub_count
                total_own += sub_own
                total_boundary += sub_boundary
            elif not started:
                sub_count, sub_own, sub_boundary = walk(pos + 1, digit, digit, False, True, next_tight)
                total_count += sub_count
                total_own += sub_own + sub_count
                total_boundary += sub_boundary
            else:
                gain = 1 if digit != last_digit else 0
                sub_count, sub_own, sub_boundary = walk(pos + 1, first_digit, digit, True, True, next_tight)
                total_count += sub_count
                total_own += sub_own + sub_count * gain
                total_boundary += sub_boundary
        return (total_count, total_own, total_boundary)

    _, own_sum, boundary_sum = walk(0, 0, 0, False, False, True)
    return own_sum - boundary_sum


def invert_length_oracle(target_length):
    if target_length <= 9:
        return target_length
    low_value = 1
    high_value = 1
    while dp_compressed_length(high_value) <= target_length:
        high_value *= 10
    while low_value < high_value:
        mid_value = (low_value + high_value + 1) // 2
        if dp_compressed_length(mid_value) <= target_length:
            low_value = mid_value
        else:
            high_value = mid_value - 1
    return low_value


def oracle(text):
    tokens = text.split()
    lines = [str(invert_length_oracle(int(token))) for token in tokens]
    return "\n".join(lines) + ("\n" if lines else "")


def run_oracle_assertions():
    prev_char = ""
    running_len = 0
    for value in range(1, 2001):
        for ch in str(value):
            if ch != prev_char:
                running_len += 1
                prev_char = ch
        assert dp_compressed_length(value) == running_len
    assert brute_sequence_length(12) == 13
    assert oracle("13\n") == "12\n"
    assert dp_compressed_length(99) == 171
    assert dp_compressed_length(899) + 2 == dp_compressed_length(900) + 1 or dp_compressed_length(900) - dp_compressed_length(899) == 2
    assert dp_compressed_length(999) == 2601


def main():
    run_oracle_assertions()
    max_legal_m = 10 ** 18
    max_legal_n = invert_length_oracle(max_legal_m)
    max_input_bytes = len(f"{max_legal_m}\n")
    max_output_bytes = len(f"{max_legal_n}\n")

    suite = Suite(
        "LQDNUMS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("13\n")

    tiny_values = [1, 2, 3, 9, 10, 11]
    for value in tiny_values:
        suite.add("02_tiny", f"n{value}", f"{dp_compressed_length(value)}\n")

    boundary_values = [
        99, 100, 101,
        899, 900, 999, 1000, 1001,
        9999, 10000,
        10 ** 16 - 1, 10 ** 16, 10 ** 16 + 1,
        max_legal_n - 2,
    ]
    for idx, value in enumerate(boundary_values):
        suite.add("03_boundary", f"b{idx:02d}", f"{dp_compressed_length(value)}\n")

    structured_values = [
        111, 222, 11111, 888888, 999999999999999,
        10101010, 121212121212, 989898989898989,
        45, 56, 890, 9000, 1000000000000002, 9000000000000000,
    ]
    for idx, value in enumerate(structured_values):
        suite.add("04_structured", f"st{idx:02d}", f"{dp_compressed_length(value)}\n")

    adversarial_values = [
        89, 90, 8999, 9000, 8999999999999999, 9000000000000000 - 1,
        19999, 20000, 79999999, 80000000,
        1111111111111111, 5555555555555555,
        10000000000000002, 10000000000000001,
        39999999999999999, 40000000000000000,
    ]
    seen_adversarial = set()
    adv_idx = 0
    for value in adversarial_values:
        target = dp_compressed_length(value)
        if value <= max_legal_n and target not in seen_adversarial:
            key = f"{target}\n"
            if key not in {case["text"] for case in suite.cases}:
                seen_adversarial.add(target)
                suite.add("05_adversarial", f"a{adv_idx:02d}", key)
                adv_idx += 1

    used_random_targets = {case["text"] for case in suite.cases}

    def make_random_block(rng, per_seed):
        for step in range(per_seed):
            bucket = rng.randint(0, 3)
            if bucket == 0:
                candidate = rng.randint(1, 10000)
            elif bucket == 1:
                candidate = rng.randint(10000, 10 ** 9)
            elif bucket == 2:
                candidate = rng.randint(10 ** 9, 10 ** 14)
            else:
                candidate = rng.randint(10 ** 14, max_legal_n)
            text = f"{dp_compressed_length(candidate)}\n"
            if text not in used_random_targets:
                used_random_targets.add(text)
                return text
        candidate = rng.randint(10 ** 10, max_legal_n)
        text = f"{dp_compressed_length(candidate)}\n"
        used_random_targets.add(text)
        return text

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for value in range(13, 33):
            items.append((f"n{value}", f"{dp_compressed_length(value)}\n"))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_m", f"{dp_compressed_length(max_legal_n)}\n")
    suite.add("09_max_output", "max_n", f"{dp_compressed_length(max_legal_n - 1)}\n")

    suite.add("10_format", "spaces", f"   {dp_compressed_length(12345)}   \n")
    suite.add("10_format", "blank_around", f"\n{dp_compressed_length(89012)}\n\n")

    suite.add("11_state", "pow12_minus1", f"{dp_compressed_length(10 ** 12 - 1)}\n")
    suite.add("11_state", "pow12_exact", f"{dp_compressed_length(10 ** 12)}\n")

    numeric_values = [
        (1 << 31) - 1,
        1 << 31,
        (1 << 32) - 1,
        1 << 32,
        10 ** 9,
        10 ** 10,
        1 << 53,
        1 << 55,
    ]
    for idx, value in enumerate(numeric_values):
        suite.add("12_numeric", f"num{idx:02d}", f"{dp_compressed_length(value)}\n")

    long_run_values = [
        max_legal_n - 100,
        max_legal_n - 12345,
        max_legal_n - 999999,
        max_legal_n - 543210987,
    ]
    for idx, value in enumerate(long_run_values):
        suite.add("13_long_run", f"lr{idx:02d}", f"{dp_compressed_length(value)}\n")

    suite.add("14_extreme", "max_crlf", f"{dp_compressed_length(max_legal_n - 7)}\r\n", raw=True, expected=f"{max_legal_n - 7}\n")
    suite.add("14_extreme", "max_notrail", f"{dp_compressed_length(max_legal_n - 13)}", raw=True, expected=f"{max_legal_n - 13}\n")

    suite.add("15_envelope", "no_newline", f"{dp_compressed_length(123456)}", raw=True, expected="123456\n")
    suite.add("15_envelope", "leading_zeros", f"0000{dp_compressed_length(4567)}\n")
    suite.add("15_envelope", "tabs", f"\t{dp_compressed_length(789)}\t\n")
    suite.add("15_envelope", "crlf", f"{dp_compressed_length(23456)}\r\n", raw=True, expected="23456\n")
    suite.add("15_envelope", "trailing_spaces", f"{dp_compressed_length(67890)}   \n")
    suite.add("15_envelope", "leading_blank", f"\n{dp_compressed_length(34567)}\n")

    suite.skip("16_recursion", "Input is a single scalar integer M with no graph, tree, or nested structure, so the algorithm is purely iterative binary search with zero recursion.")
    suite.skip("17_memory", "Input is a single integer M <= 10^18 and output is a single integer N, so total storage is O(1) fixed arrays of 19 integers with no large allocation.")
    suite.skip("18_precision", "Input M, output N, and all digit-count formulas are exact integers with no floating-point numbers, ratios, or rounding tolerances in the statement.")
    suite.skip("19_collision", "Single scalar integer M is solved directly by binary search and digit counting without hash tables, sets, or key-lookup containers that can collide.")
    suite.skip("20_heuristic_trap", "The compressed length function L(N) is strictly increasing and inverted exactly by binary search, so no greedy heuristic or local approximation is used.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
