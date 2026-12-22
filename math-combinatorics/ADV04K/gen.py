#!/usr/bin/env python3
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO_TOOLS = ROOT
while REPO_TOOLS != REPO_TOOLS.parent and not (REPO_TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO_TOOLS = REPO_TOOLS.parent
sys.path.insert(0, str(REPO_TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def parse_gaussian(text):
    real_part = 0
    imag_part = 0
    for ch in text:
        digit = ord(ch) - ord("0")
        next_real = -real_part - imag_part + digit
        next_imag = real_part - imag_part
        real_part = next_real
        imag_part = next_imag
    return real_part, imag_part


def format_gaussian(real_part, imag_part):
    if real_part == 0 and imag_part == 0:
        return "0"
    digits = []
    while real_part != 0 or imag_part != 0:
        if (real_part + imag_part) & 1:
            digits.append("1")
            real_part -= 1
        else:
            digits.append("0")
        next_real = (-real_part + imag_part) // 2
        next_imag = (-real_part - imag_part) // 2
        real_part = next_real
        imag_part = next_imag
    digits.reverse()
    return "".join(digits)


def eval_expr(left_text, operator, right_text):
    left_real, left_imag = parse_gaussian(left_text)
    right_real, right_imag = parse_gaussian(right_text)
    if operator == "+":
        out_real = left_real + right_real
        out_imag = left_imag + right_imag
    elif operator == "-":
        out_real = left_real - right_real
        out_imag = left_imag - right_imag
    elif operator == "*":
        out_real = left_real * right_real - left_imag * right_imag
        out_imag = left_real * right_imag + left_imag * right_real
    else:
        raise ValueError(f"unsupported operator {operator!r}")
    return format_gaussian(out_real, out_imag)


def oracle(raw_input):
    tokens = raw_input.split()
    test_count = int(tokens[0])
    lines = []
    cursor = 1
    for _ in range(test_count):
        left_text = tokens[cursor]
        operator = tokens[cursor + 1]
        right_text = tokens[cursor + 2]
        cursor += 3
        lines.append(eval_expr(left_text, operator, right_text))
    return "\n".join(lines) + "\n"


def format_case(expressions):
    return str(len(expressions)) + "\n" + "\n".join(expressions) + "\n"


def base_powers(limit=100):
    powers = [(1, 0)]
    for _ in range(limit - 1):
        prev_real, prev_imag = powers[-1]
        powers.append((-prev_real - prev_imag, prev_real - prev_imag))
    return powers


def extremal_strings(limit=100):
    powers = base_powers(limit)
    seen = {}
    for deg in range(360):
        angle = math.radians(deg)
        dir_x = math.cos(angle)
        dir_y = math.sin(angle)
        bits = []
        val_x = 0
        val_y = 0
        for power_x, power_y in powers:
            if power_x * dir_x + power_y * dir_y > 0:
                bits.append("1")
                val_x += power_x
                val_y += power_y
            else:
                bits.append("0")
        bits.reverse()
        seen[(val_x, val_y)] = "".join(bits)
    return list(seen.items())


def best_output_pair():
    items = extremal_strings(100)
    best_len = 0
    best_pair = None
    for (left_x, left_y), left_str in items:
        for (right_x, right_y), right_str in items:
            prod = format_gaussian(
                left_x * right_x - left_y * right_y,
                left_x * right_y + left_y * right_x,
            )
            if len(prod) > best_len:
                best_len = len(prod)
                best_pair = (left_str, right_str)
    return best_pair, best_len


def random_operand(rng, min_len, max_len, density):
    length = rng.randint(min_len, max_len)
    if density <= 0.0:
        return "0" * length
    return "".join("1" if rng.random() < density else "0" for _ in range(length))


def make_random_block(rng, per_seed):
    ops = ("+", "-", "*")
    expressions = []
    for index in range(per_seed):
        mode = index % 4
        if mode == 0:
            density_left = rng.uniform(0.05, 0.25)
            density_right = rng.uniform(0.05, 0.25)
            min_len, max_len = 1, 100
        elif mode == 1:
            density_left = rng.uniform(0.4, 0.6)
            density_right = rng.uniform(0.4, 0.6)
            min_len, max_len = 1, 100
        elif mode == 2:
            density_left = rng.uniform(0.8, 0.99)
            density_right = rng.uniform(0.8, 0.99)
            min_len, max_len = 50, 100
        else:
            density_left = rng.uniform(0.0, 1.0)
            density_right = rng.uniform(0.0, 1.0)
            min_len, max_len = 1, 20
        left_text = random_operand(rng, min_len, max_len, density_left)
        right_text = random_operand(rng, min_len, max_len, density_right)
        operator = ops[rng.randrange(3)]
        expressions.append(f"{left_text} {operator} {right_text}")
    return format_case(expressions)


def build_suite():
    assert eval_expr("11", "-", "11") == "0"
    assert eval_expr("1", "+", "1") == "1100"
    assert eval_expr("1100", "*", "1100") == "111010000"
    assert eval_expr("1101", "-", "11") == "111010110"
    assert eval_expr("111", "*", "1") == "111"

    max_pair, max_prod_len = best_output_pair()
    max_input_bytes = 5 + 1000 * (100 + 3 + 100 + 1)
    max_output_bytes = 1000 * (max_prod_len + 1)

    suite = Suite(
        "ADV04K",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    sample_text = (
        "5\n"
        "11 - 11\n"
        "1 + 1\n"
        "1100 * 1100\n"
        "1101 - 11\n"
        "111 * 1\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "zeros_and_ones", format_case([
        "0 + 0", "0 - 0", "0 * 0", "0 + 1", "1 + 0", "0 - 1",
        "1 - 0", "1 - 1", "1 + 1", "1 * 0", "0 * 1", "1 * 1",
    ]))
    suite.add("02_tiny", "single_sub", format_case(["0 - 1"]))
    suite.add("02_tiny", "single_zero", format_case(["0 * 0"]))
    suite.add("02_tiny", "two_bit_mix", format_case([
        "10 + 10", "10 - 10", "10 * 10", "11 + 11", "11 * 11", "10 - 11", "11 - 10",
    ]))

    powers_list = ["1" + "0" * shift for shift in range(100)]
    suite.add("03_boundary", "all_single_powers", format_case(
        [f"{powers_list[idx]} + {powers_list[idx]}" for idx in range(100)]
        + [f"{powers_list[idx]} - {powers_list[(idx + 1) % 100]}" for idx in range(100)]
        + [f"{powers_list[idx]} * {powers_list[99 - idx]}" for idx in range(100)]
    ))
    suite.add("03_boundary", "max_len_single_bits", format_case([
        f"{'1' + '0' * 99} * {'1' + '0' * 99}",
        f"{'1' + '0' * 99} + {'1' + '0' * 99}",
        f"{'1' + '0' * 99} - {'1' + '0' * 99}",
        f"{'0' * 100} + {'1' + '0' * 99}",
        f"{'0' * 100} - {'1' + '0' * 99}",
        f"{'0' * 100} * {'1' * 100}",
        f"{'1' * 100} * {'1'}",
        f"{'1'} - {'1' * 100}",
        f"{'1' * 99} * {'1' * 99}",
        f"{'1' * 99} + {'1' * 100}",
    ]))
    suite.add("03_boundary", "small_integer_reps", format_case([
        "1100 + 1100",
        "1100 - 11101",
        "11101 + 11101",
        "11101 * 11101",
        "11101 * 1100",
        "11100 + 1100",
        "1101 - 1101",
        "10001 + 1101",
        "10000 * 10000",
        "11 * 11",
        "111 * 111",
        "11 * 111",
    ]))
    suite.add("03_boundary", "leading_zero_edges", format_case([
        f"{'0' * 99}1 + {'0' * 99}1",
        f"{'0' * 99}1 - {'0' * 98}10",
        f"{'0' * 100} - {'0' * 100}",
        f"{'0' * 90}{'1' * 10} * {'0' * 90}{'1' * 10}",
    ]))

    patterns = [
        "1" * 100,
        "10" * 50,
        "01" * 50,
        "1100" * 25,
        "0011" * 25,
        "11110000" * 12 + "1111",
        "1000" * 25,
        "10000000" * 12 + "1000",
    ]
    suite.add("04_structured", "periodic_products", format_case(
        [f"{left_pat} * {right_pat}" for left_pat in patterns for right_pat in patterns]
    ))
    suite.add("04_structured", "periodic_sums", format_case(
        [f"{left_pat} + {right_pat}" for left_pat in patterns for right_pat in patterns]
    ))
    suite.add("04_structured", "periodic_diffs", format_case(
        [f"{left_pat} - {right_pat}" for left_pat in patterns for right_pat in patterns]
    ))
    suite.add("04_structured", "equal_and_reverse", format_case(
        [f"{pat} - {pat}" for pat in patterns]
        + [f"{pat} + {pat[::-1]}" for pat in patterns]
        + [f"{pat} * {pat[::-1]}" for pat in patterns]
    ))
    suite.add("04_structured", "prefix_staircase", format_case(
        [f"{'1' * length} * {'1' * (101 - length)}" for length in range(1, 101)]
        + [f"{'1' * length} - {'1' * (101 - length)}" for length in range(1, 101)]
    ))

    extremals = [text for _, text in extremal_strings(100)]
    suite.add("05_adversarial", "max_convolution_carry", format_case(
        [f"{'1' * length} * {'1' * length}" for length in range(20, 101)]
        + [f"{'1' * 100} * {'1' * 100}"] * 20
    ))
    suite.add("05_adversarial", "extremal_products", format_case(
        [f"{left_ext} * {right_ext}" for left_ext in extremals for right_ext in extremals]
    ))
    suite.add("05_adversarial", "extremal_add_sub", format_case(
        [f"{left_ext} + {right_ext}" for left_ext in extremals for right_ext in extremals]
        + [f"{left_ext} - {right_ext}" for left_ext in extremals for right_ext in extremals]
    ))
    suite.add("05_adversarial", "sparse_carry_ripples", format_case([
        f"{'1' * 100} - {'1' + '0' * 99}",
        f"{'0' * 99}1 - {'1' * 100}",
        f"{'10' * 50} - {'01' * 50}",
        f"{'01' * 50} - {'10' * 50}",
        f"{'1' + '0' * 98 + '1'} * {'1' * 100}",
        f"{'1' + '0' * 49 + '1' + '0' * 49} * {'1' + '0' * 49 + '1' + '0' * 49}",
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=40)

    small_vals = [
        "0", "1", "10", "11", "100", "101", "110", "111",
    ]
    suite.add("07_exhaustive", "three_bit_add_sub", format_case(
        [f"{left_val} + {right_val}" for left_val in small_vals for right_val in small_vals]
        + [f"{left_val} - {right_val}" for left_val in small_vals for right_val in small_vals]
    ))
    suite.add("07_exhaustive", "three_bit_mul", format_case(
        [f"{left_val} * {right_val}" for left_val in small_vals for right_val in small_vals]
    ))

    import random as stdlib_random
    max_rng = stdlib_random.Random(20269991)
    suite.add("08_max_input", "thousand_len100_mul", format_case([
        f"{random_operand(max_rng, 100, 100, 0.75)} * {random_operand(max_rng, 100, 100, 0.75)}"
        for _ in range(1000)
    ]))

    suite.add("09_max_output", "thousand_max_len", format_case(
        [f"{max_pair[0]} * {max_pair[1]}" for _ in range(1000)]
    ))
    mixed_extremals = [
        f"{extremals[idx % len(extremals)]} * {extremals[(idx // len(extremals)) % len(extremals)]}"
        for idx in range(1000)
    ]
    suite.add("09_max_output", "thousand_extremal_mix", format_case(mixed_extremals))

    suite.add("10_format", "wide_spaces_tabs", (
        "4\n"
        "   11    -   11   \n"
        "\t1\t+\t1\t\n"
        "\n"
        "  1100   *   1100  \n"
        "\n"
        "1101\t-\t11   \n"
    ))
    suite.add("10_format", "blank_lines_only", (
        "\n\n3\n\n"
        "111 * 1\n\n\n"
        "1100 + 1100\n\n"
        "0 - 1\n\n"
    ))

    suite.add("11_state", "big_then_zero", format_case([
        f"{'1' * 100} * {'1' * 100}" if idx % 2 == 0 else "0 + 0"
        for idx in range(1000)
    ]))
    suite.add("11_state", "carry_leak_probe", format_case([
        (f"{max_pair[0]} * {max_pair[1]}" if idx % 4 == 0
         else ("1 - 1" if idx % 4 == 1
               else (f"{'0' * 100} * {'1' * 100}" if idx % 4 == 2
                     else "1 + 0")))
        for idx in range(1000)
    ]))

    suite.add("12_numeric", "int64_overflow_guard", format_case([
        f"{extremals[idx]} * {extremals[idx]}" for idx in range(len(extremals))
    ] + [
        f"{extremals[idx]} * {extremals[(idx + 1) % len(extremals)]}"
        for idx in range(len(extremals))
    ] + [
        f"{extremals[idx]} - {extremals[(idx + 4) % len(extremals)]}"
        for idx in range(len(extremals))
    ]))
    suite.add("12_numeric", "negative_carry_signs", format_case([
        "0 - 1",
        "0 - 10",
        "0 - 11",
        "0 - 100",
        "0 - 1100",
        "0 - 11101",
        "0 - 111010000",
        "1 - 11101",
        "11101 - 1",
        "11101 * 11101",
        "11101 * 11100",
        "11100 - 1100",
        "111010000 - 10000",
        "10000 - 111010000",
    ]))
    suite.add("12_numeric", "unit_roots_and_quadrants", format_case([
        "11 * 11",
        "11 * 111",
        "111 * 111",
        "11 + 111",
        "11 - 111",
        "111 - 11",
        "10 * 10",
        "100 * 100",
        "10000 * 10000",
        "111010000 * 10000",
    ]))

    suite.add("13_long_run", "thousand_all_ones_mul", format_case(
        [f"{'1' * 100} * {'1' * 100}" for _ in range(1000)]
    ))
    long_rng = stdlib_random.Random(20267773)
    suite.add("13_long_run", "thousand_dense_ops", format_case([
        f"{random_operand(long_rng, 100, 100, 0.9)} {('*', '+', '-')[idx % 3]} {random_operand(long_rng, 100, 100, 0.9)}"
        for idx in range(1000)
    ]))

    suite.add("14_extreme", "combined_max_envelope", format_case([
        (f"{max_pair[0]} * {max_pair[1]}" if idx % 3 == 0
         else (f"{'1' * 100} * {'1' * 100}" if idx % 3 == 1
               else f"{extremals[idx % len(extremals)]} - {extremals[(idx + 3) % len(extremals)]}"))
        for idx in range(1000)
    ]))

    suite.add("15_envelope", "crlf_tabs_leading_zeros", (
        "5\r\n"
        "00011\t-\t0011  \r\n"
        "00001 + 00001\r\n"
        "001100 * 001100\r\n"
        "0001101 - 00011\r\n"
        "000000 * 001111\r\n"
    ), raw=True)
    suite.add("15_envelope", "no_trailing_newline", (
        "3\n"
        "1 + 1\n"
        "1101 - 11\n"
        f"{'1' * 100} * {'1' * 100}"
    ), raw=True)
    suite.add("15_envelope", "trailing_whitespace_eof", (
        "4  \r\n"
        "0001 - 0001   \r\n"
        "\t0000000\t+\t0000001\t\r\n"
        "0000111 * 0000001\r\n"
        f"{'0' * 99}1 * {'0' * 99}1   "
    ), raw=True)

    suite.skip(
        "16_recursion",
        "Expression grammar has no nesting or recursion; each line is one binary operation on two <=100-digit operands.",
    )

    mem_exprs = []
    seed_pattern = "11010010111000101011010111100100101101001110010101" * 2
    for shift in range(1000):
        left_rot = seed_pattern[shift % 100:] + seed_pattern[:shift % 100]
        right_rot = seed_pattern[(shift * 7 + 13) % 100:] + seed_pattern[:(shift * 7 + 13) % 100]
        mem_exprs.append(f"{left_rot} * {right_rot}")
    suite.add("17_memory", "thousand_rotated_mul", format_case(mem_exprs))

    suite.add("18_precision", "signed_carry_exactness", format_case([
        f"{'10' * 50} - {'01' * 50}",
        f"{'1001' * 25} - {'0110' * 25}",
        f"{'1' * 100} * {'1' * 100}",
        f"{'10' * 50} * {'10' * 50}",
        f"{'10' * 50} * {'01' * 50}",
        f"{'111' * 33}1 - {'101' * 33}1",
        f"{'11101' * 20} + {'11101' * 20}",
        f"{'11101' * 20} * {'11101' * 20}",
    ] + [
        f"{'0' * (99 - k)}{'1' * (k + 1)} - {'1' * 100}"
        for k in range(100)
    ]))

    suite.skip(
        "19_collision",
        "No hashing, maps, or keyed grouping exist; each test case evaluates one independent fixed-base expression.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Exact arithmetic in base -1+i has a unique canonical digit representation and no greedy or heuristic choices.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
