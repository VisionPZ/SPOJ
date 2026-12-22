#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 10 ** 15
FIB_TABLE = [1, 1, 2]
while len(FIB_TABLE) <= 80:
    FIB_TABLE.append(FIB_TABLE[-1] + FIB_TABLE[-2])


def to_zeckendorf_bits(value):
    if value == 0:
        return [0]
    bits = []
    remaining = value
    started = False
    for index in range(len(FIB_TABLE) - 1, 0, -1):
        weight = FIB_TABLE[index]
        if remaining >= weight:
            bits.append(1)
            remaining -= weight
            started = True
        elif started:
            bits.append(0)
    return bits


def count_ones_up_to(upper_value):
    if upper_value <= 0:
        return 0
    digits = tuple(to_zeckendorf_bits(upper_value))
    total_len = len(digits)

    @lru_cache(maxsize=None)
    def dp(position, prev_one, tight):
        if position == total_len:
            return (1, 0)
        upper_digit = digits[position] if tight else 1
        valid_count = 0
        ones_total = 0
        for chosen in (0, 1):
            if chosen > upper_digit:
                continue
            if prev_one and chosen == 1:
                continue
            sub_count, sub_ones = dp(
                position + 1, chosen, tight and (chosen == upper_digit)
            )
            valid_count += sub_count
            ones_total += sub_ones + (sub_count if chosen == 1 else 0)
        return (valid_count, ones_total)

    return dp(0, 0, True)[1]


def solve_int(total_bits):
    if total_bits <= 0:
        return 0
    remaining = total_bits
    bit_length = 1
    while True:
        group_count = FIB_TABLE[bit_length + 1] - FIB_TABLE[bit_length]
        group_bits = bit_length * group_count
        if remaining <= group_bits:
            break
        remaining -= group_bits
        bit_length += 1
    full_numbers, partial_bits = divmod(remaining, bit_length)
    answer = count_ones_up_to(FIB_TABLE[bit_length] + full_numbers - 1)
    if partial_bits > 0:
        partial_digits = to_zeckendorf_bits(FIB_TABLE[bit_length] + full_numbers)
        answer += sum(partial_digits[:partial_bits])
    return answer


def oracle(text):
    value = int(text.strip())
    return f"{solve_int(value)}\n"


def check_known_constants():
    assert solve_int(1) == 1
    assert solve_int(2) == 2
    assert solve_int(10) == 6
    assert solve_int(20) == 10
    stream = []
    natural = 1
    while len(stream) < 300:
        stream.extend(to_zeckendorf_bits(natural))
        natural += 1
    running = 0
    for prefix_len in range(1, 301):
        running += stream[prefix_len - 1]
        assert solve_int(prefix_len) == running


def block_start_and_end(target_length):
    cumulative = 0
    for bit_length in range(1, target_length):
        group_count = FIB_TABLE[bit_length + 1] - FIB_TABLE[bit_length]
        cumulative += bit_length * group_count
    cur_count = FIB_TABLE[target_length + 1] - FIB_TABLE[target_length]
    return cumulative + 1, cumulative + target_length * cur_count


def build_extreme_alternating():
    start_pos, _ = block_start_and_end(63)
    offset = 0
    for index in range(61, 0, -2):
        offset += FIB_TABLE[index]
    max_offset = (MAX_N - start_pos) // 63
    while offset > max_offset:
        offset -= FIB_TABLE[len(to_zeckendorf_bits(offset))]
    candidate = start_pos + offset * 63 + 62
    while candidate > MAX_N:
        candidate -= 63
    return candidate


def main():
    check_known_constants()
    max_output_bytes = len(oracle(f"{MAX_N}\n").encode("utf-8"))
    suite = Suite(
        "SPFIBO",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(f"{MAX_N}\n".encode("utf-8")),
        max_output_bytes=max_output_bytes,
    )
    used_values = set()

    def register(cls, label, value, seed=""):
        used_values.add(value)
        suite.add(cls, label, f"{value}\n", seed=seed)

    used_values.add(2)
    suite.sample("2\n")

    for value in (1, 3, 4, 5, 6):
        register("02_tiny", f"n{value}", value)

    for length in (3, 4, 5, 6, 10, 20, 40, 62):
        start_pos, end_pos = block_start_and_end(length)
        for label, value in (
            (f"b{length}_end", end_pos),
            (f"b{length}_next", end_pos + 1),
        ):
            if 1 <= value <= MAX_N and value not in used_values:
                register("03_boundary", label, value)
        if 1 <= start_pos <= MAX_N and start_pos not in used_values:
            register("03_boundary", f"b{length}_start", start_pos)
    register("03_boundary", "max_minus_1", MAX_N - 1)

    for label, value in (
        ("pow10_1", 10),
        ("pow10_2", 100),
        ("pow10_3", 1000),
        ("pow10_6", 10 ** 6),
        ("pow10_9", 10 ** 9),
        ("pow10_12", 10 ** 12),
        ("pow10_14", 10 ** 14),
        ("pow2_10", 1 << 10),
        ("pow2_20", 1 << 20),
        ("pow2_30", 1 << 30),
        ("pow2_40", 1 << 40),
        ("pow2_48", 1 << 48),
        ("all_nines_3", 999),
        ("all_nines_6", 999999),
        ("fib_30", FIB_TABLE[30]),
        ("fib_50", FIB_TABLE[50]),
        ("fib_70", FIB_TABLE[70]),
    ):
        if value not in used_values:
            register("04_structured", label, value)

    start_62, end_62 = block_start_and_end(62)
    start_63, _ = block_start_and_end(63)
    alt_62 = sum(FIB_TABLE[idx] for idx in range(60, 2, -2))
    register("05_adversarial", "alt62_partial61", start_62 + alt_62 * 62 + 61)
    register("05_adversarial", "alt62_partial1", start_62 + alt_62 * 62 + 1)
    register("05_adversarial", "alt62_exact", start_62 + alt_62 * 62)
    register("05_adversarial", "min_rem62", start_62 + 62 + 1)
    register("05_adversarial", "min_rem63", start_63 + 63 + 1)
    register("05_adversarial", "end62_minus2", end_62 - 2)
    register("05_adversarial", "two_bits_into_63", start_63 + 1)
    register("05_adversarial", "near_max_partial62", MAX_N - 62)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        if seed < 8:
            value = rng.randint(1, 10 ** 6)
        elif seed < 16:
            value = rng.randint(10 ** 6 + 1, 10 ** 12)
        elif seed < 24:
            value = rng.randint(10 ** 12 + 1, MAX_N - 1000)
        else:
            value = rng.randint(MAX_N - 10 ** 14, MAX_N - 100)
        while value in used_values:
            value -= 1
        register("06_random", f"s{seed:02d}", value, seed=seed)

    for value in range(7, 25):
        if value not in used_values:
            register("07_exhaustive", f"n{value}", value)

    register("08_max_input", "max_n", MAX_N)
    register("09_max_output", "max_out_alt", MAX_N - 1 if (MAX_N - 1) not in used_values else 999999999999990)

    suite.add("10_format", "spaces", "  25  \n")
    suite.add("10_format", "blank_lines", "\n\n42\n\n")
    suite.add("10_format", "leading_zeros", "0000100000\n")

    register("11_state", "state_a", 123456789012345)
    register("11_state", "state_b", 98765432109876)

    for label, value in (
        ("i32_max", 2147483647),
        ("i32_max_plus1", 2147483648),
        ("u32_max", 4294967295),
        ("u32_max_plus1", 4294967296),
        ("half_max", 500000000000000),
        ("ten_e13", 10 ** 13),
    ):
        if value not in used_values:
            register("12_numeric", label, value)

    register("13_long_run", "near_max_a", MAX_N - 2)
    register("13_long_run", "near_max_b", MAX_N - 3)

    extreme_value = build_extreme_alternating()
    while extreme_value in used_values:
        extreme_value -= 1
    register("14_extreme", "max_alt63", extreme_value)

    suite.add("15_envelope", "no_newline", "77", raw=True)
    suite.add("15_envelope", "tab_zeros_crlf", "\t00000012345\r\n", raw=True)
    suite.add("15_envelope", "blank_crlf_spaces", "\r\n  99999999999  \r\n", raw=True)

    suite.skip(
        "16_recursion",
        "Single integer N <= 10^15; the iterative Fibonacci recurrence uses fixed depth <= 70 with no input-driven recursion.",
    )
    suite.skip(
        "17_memory",
        "Single integer N <= 10^15; the problem has no arrays or input-sized allocations, only constant-size Fibonacci tables.",
    )
    suite.skip(
        "18_precision",
        "Input and output are exact integers with N <= 10^15 and K < 3*10^14; no floating-point arithmetic or rounding occurs.",
    )
    suite.skip(
        "19_collision",
        "Input is a single scalar integer N with no keys, sets, or hash tables defined by the problem statement.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Exact mathematical count of bit 1 in the first N Zeckendorf bits; no greedy or heuristic optimization choice exists.",
    )

    suite.write()


if __name__ == "__main__":
    main()
