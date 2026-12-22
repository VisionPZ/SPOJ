#!/usr/bin/env python3
from __future__ import annotations

import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 20 * (20 + 1)
MAX_OUTPUT_BYTES = 20 * (2 + 1)


def nonzero_digit_product(token: str) -> int:
    product = 1
    for ch in token:
        digit = ord(ch) - 48
        if digit > 0:
            product *= digit
    return product


def brute_two_squares(value: int) -> int:
    count = 0
    limit = math.isqrt(value // 2)
    for first in range(limit + 1):
        rem = value - first * first
        second = math.isqrt(rem)
        if second * second == rem:
            count += 1
    return count


def factor_digit_exponents(token: str) -> tuple[int, int, int, int]:
    exp2 = 0
    exp3 = 0
    exp5 = 0
    exp7 = 0
    for ch in token:
        digit = ord(ch) - 48
        if digit == 2:
            exp2 += 1
        elif digit == 3:
            exp3 += 1
        elif digit == 4:
            exp2 += 2
        elif digit == 5:
            exp5 += 1
        elif digit == 6:
            exp2 += 1
            exp3 += 1
        elif digit == 7:
            exp7 += 1
        elif digit == 8:
            exp2 += 3
        elif digit == 9:
            exp3 += 2
    return exp2, exp3, exp5, exp7


def gaussian_mul(left: tuple[int, int], right: tuple[int, int]) -> tuple[int, int]:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def gaussian_pow(base: tuple[int, int], exp: int) -> tuple[int, int]:
    result = (1, 0)
    cur = base
    rem = exp
    while rem > 0:
        if rem & 1:
            result = gaussian_mul(result, cur)
        cur = gaussian_mul(cur, cur)
        rem >>= 1
    return result


def gaussian_oracle_token(token: str) -> int:
    exp2, exp3, exp5, exp7 = factor_digit_exponents(token)
    if (exp3 & 1) or (exp7 & 1):
        return 0
    reduced_target = (1 << exp2) * (5 ** exp5)
    base_two = gaussian_pow((1, 1), exp2)
    pairs: set[tuple[int, int]] = set()
    for pick in range(exp5 + 1):
        part_pos = gaussian_pow((2, 1), pick)
        part_neg = gaussian_pow((2, -1), exp5 - pick)
        combined = gaussian_mul(base_two, gaussian_mul(part_pos, part_neg))
        first = abs(combined[0])
        second = abs(combined[1])
        assert first * first + second * second == reduced_target
        if first > second:
            first, second = second, first
        pairs.add((first, second))
    return len(pairs)


def oracle(text: str) -> str:
    tokens = text.split()
    lines = [str(gaussian_oracle_token(token)) for token in tokens]
    return "\n".join(lines) + "\n" if lines else ""


def self_check() -> None:
    sample_in = "5\n7\n78185824586267361855\n"
    sample_out = "1\n0\n3\n"
    assert oracle(sample_in) == sample_out
    for value in range(1, 2000):
        token = str(value)
        prod = nonzero_digit_product(token)
        assert gaussian_oracle_token(token) == brute_two_squares(prod), token
    sample_prod = nonzero_digit_product("78185824586267361855")
    assert sample_prod == (2 ** 22) * (3 ** 4) * (5 ** 4) * (7 ** 2)
    assert brute_two_squares(sample_prod) == 3
    for digits_str in ("55555555555555555555", "99999999999999999999"):
        assert gaussian_oracle_token(digits_str) == (
            11 if digits_str[0] == "5" else 1
        )


def make_random_block(rng, count: int) -> str:
    rows = []
    mode = rng.randrange(4)
    for _ in range(min(count, 20)):
        length = rng.randint(1, 20)
        if mode == 0:
            first = str(rng.randint(1, 9))
            rest = [str(rng.randint(0, 9)) for _ in range(length - 1)]
            rows.append(first + "".join(rest))
        elif mode == 1:
            alphabet = "0124589"
            first = rng.choice("124589")
            rest = [rng.choice(alphabet) for _ in range(length - 1)]
            rows.append(first + "".join(rest))
        elif mode == 2:
            alphabet = "123456789"
            digits = [rng.choice(alphabet) for _ in range(length)]
            if digits.count("3") % 2 == 1:
                digits[0] = "5"
            rows.append("".join(digits))
        else:
            alphabet = "05736982"
            first = rng.choice("5736982")
            rest = [rng.choice(alphabet) for _ in range(length - 1)]
            rows.append(first + "".join(rest))
    return "\n".join(rows) + "\n"


def main() -> None:
    self_check()
    suite = Suite(
        "SQUA_REV",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("5\n7\n78185824586267361855\n")

    suite.add("02_tiny", "single_1", "1")
    suite.add("02_tiny", "single_5", "5")
    suite.add("02_tiny", "single_7", "7")
    suite.add("02_tiny", "pair_25", "25\n50")

    suite.add("03_boundary", "all_single_digits", "\n".join(str(d) for d in range(1, 10)))
    suite.add("03_boundary", "powers_of_ten", "\n".join(str(10 ** k) for k in range(20)))
    suite.add("03_boundary", "max_20_nines", "9" * 20)
    suite.add("03_boundary", "max_20_fives", "5" * 20)
    suite.add("03_boundary", "zero_interleaved_max", "50" * 10)

    suite.add(
        "04_structured",
        "repeated_digits",
        "\n".join(str(d) * 20 for d in range(1, 10)),
    )
    suite.add(
        "04_structured",
        "ascending_digits",
        "\n".join("1234567890123456789"[:k] for k in range(1, 20)),
    )
    suite.add(
        "04_structured",
        "descending_digits",
        "\n".join("9876543210987654321"[:k] for k in range(1, 20)),
    )
    suite.add(
        "04_structured",
        "alternating_35_and_65",
        "\n".join(("35" * k)[:20] for k in range(1, 11))
        + "\n"
        + "\n".join(("65" * k)[:20] for k in range(1, 11)),
    )
    suite.add(
        "04_structured",
        "fives_with_zeros",
        "\n".join("5" * k + "0" * (20 - k) for k in range(1, 21)),
    )
    suite.add(
        "04_structured",
        "sevens_counts",
        "\n".join("7" * k for k in range(1, 21)),
    )

    suite.add(
        "05_adversarial",
        "three_six_nine_parity",
        "\n".join([
            "3", "6", "9", "33", "66", "99", "36", "39", "69", "369",
            "336", "366", "3366", "3369", "3669", "33669",
            "3" * 18 + "55", "3" * 19 + "5", "6" * 18 + "55", "6" * 19 + "5",
        ]),
    )
    suite.add(
        "05_adversarial",
        "seven_parity_with_fives",
        "\n".join(
            ("7" * k) + ("5" * (20 - k)) for k in range(1, 21)
        ),
    )
    suite.add(
        "05_adversarial",
        "two_factor_independence",
        "\n".join([
            "1", "2", "4", "8", "12", "24", "48", "88", "222", "444",
            "5", "25", "45", "85", "55", "255", "455", "855", "2255", "8855",
        ]),
    )
    suite.add(
        "05_adversarial",
        "square_and_double_square",
        "\n".join([
            "1", "2", "4", "8", "9", "18", "36", "72", "25", "50",
            "55", "255", "455", "855", "955", "77", "277", "7755", "27755", "5555",
        ]),
    )
    suite.add(
        "05_adversarial",
        "nines_do_not_flip_3",
        "\n".join(
            ("9" * k) + ("5" * (20 - k)) for k in range(20)
        ),
    )
    suite.add(
        "05_adversarial",
        "mixed_367_cancel",
        "\n".join([
            "36775555555555555555",
            "33667755555555555555",
            "36779955555555555555",
            "33677555555555555555",
            "36677555555555555555",
            "36755555555555555555",
            "36777555555555555555",
            "66779555555555555555",
            "33779555555555555555",
            "36779842155555555555",
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=20)

    suite.add(
        "07_exhaustive",
        "two_digit_10_to_29",
        "\n".join(str(v) for v in range(10, 30)),
    )
    suite.add(
        "07_exhaustive",
        "two_digit_30_to_49",
        "\n".join(str(v) for v in range(30, 50)),
    )
    suite.add(
        "07_exhaustive",
        "two_digit_50_to_69",
        "\n".join(str(v) for v in range(50, 70)),
    )
    suite.add(
        "07_exhaustive",
        "two_digit_70_to_89",
        "\n".join(str(v) for v in range(70, 90)),
    )
    suite.add(
        "07_exhaustive",
        "two_digit_90_to_99",
        "\n".join(str(v) for v in range(90, 100)),
    )
    triples = ["".join(t) for t in itertools.product("357", repeat=3)]
    suite.add("07_exhaustive", "all_3_digits_357_part1", "\n".join(triples[:14]))
    suite.add("07_exhaustive", "all_3_digits_357_part2", "\n".join(triples[14:]))

    suite.add("08_max_input", "twenty_max_nines", "\n".join(["9" * 20] * 20))
    suite.add(
        "08_max_input",
        "twenty_max_mixed",
        "\n".join([
            "98765432109876543210",
            "87654321098765432109",
            "76543210987654321098",
            "65432109876543210987",
            "54321098765432109876",
            "43210987654321098765",
            "32109876543210987654",
            "21098765432109876543",
            "10987654321098765432",
            "99887766554433221100",
            "55555555555555555555",
            "77777777777777777777",
            "33333333333333333333",
            "66666666666666666666",
            "88888888888888888888",
            "99999999999999999999",
            "44444444444444444444",
            "22222222222222222222",
            "11111111111111111111",
            "10000000000000000000",
        ]),
    )

    suite.add("09_max_output", "twenty_fives_eleven", "\n".join(["5" * 20] * 20))
    suite.add("09_max_output", "twenty_fives_ten", "\n".join([("5" * 19) + "1"] * 20))

    suite.add(
        "10_format",
        "blank_lines",
        "\n\n5\n\n7\n\n\n78185824586267361855\n\n25\n\n55555\n\n",
    )
    suite.add(
        "10_format",
        "spaces_around_numbers",
        "   5   \n  7\n78185824586267361855   \n  55555555555555555555  \n",
    )
    suite.add(
        "10_format",
        "single_line_separated",
        "5 7 78185824586267361855 25 50 55555 36 77 99 88",
    )

    suite.add(
        "11_state",
        "toggle_zero_nonzero",
        "\n".join([
            "5" * 20, "3", "5" * 18, "7", "5" * 16, "6", "5" * 14, "33",
            "5" * 12, "77", "5" * 10, "66", "5" * 8, "367", "5" * 6, "36",
            "5" * 4, "777", "55", "1",
        ]),
    )
    suite.add(
        "11_state",
        "odd_carryover_check",
        "\n".join([
            "3", "5", "7", "55", "6", "555", "37", "5555", "67", "55555",
            "36", "77", "3677", "99", "39", "69", "79", "3366", "7777", "5",
        ]),
    )
    suite.add(
        "11_state",
        "count_reset_check",
        "\n".join([
            "5" * 20, "1", "5" * 19, "2", "5" * 18, "4", "5" * 17, "8",
            "5" * 16, "9", "5" * 15, "33", "5" * 14, "66", "5" * 13, "77",
            "5" * 12, "10", "5" * 11, "100",
        ]),
    )

    suite.add(
        "12_numeric",
        "int64_uint64_boundaries",
        "\n".join([
            "9223372036854775807",
            "9223372036854775808",
            "18446744073709551615",
            "18446744073709551616",
            "99999999999999999999",
            "88888888888888888888",
            "77777777777777777777",
            "66666666666666666666",
            "55555555555555555555",
            "99999999999999999995",
        ]),
    )
    suite.add(
        "12_numeric",
        "product_overflow_uint64",
        "\n".join([
            "9" * 20,
            "9" * 19 + "8",
            "9" * 19 + "5",
            "8" * 20,
            "7" * 20,
            "7" * 19 + "8",
            "6" * 20,
            "5" * 20,
            "9" * 10 + "8" * 10,
            "9" * 10 + "5" * 10,
        ]),
    )
    suite.add(
        "12_numeric",
        "uint64_minus_plus",
        "\n".join([
            str((1 << 64) - 1),
            str((1 << 64) - 2),
            str(1 << 64),
            str((1 << 63) - 1),
            str(1 << 63),
            str((1 << 62) - 1),
            str((1 << 61) - 1),
            str((1 << 60) - 1),
            str((1 << 59) - 1),
            str((1 << 58) - 1),
        ]),
    )

    suite.add(
        "13_long_run",
        "twenty_full_length_varied",
        "\n".join(
            [
                "5" * 20,
                "5" * 19 + "3",
                "5" * 18 + "33",
                "5" * 19 + "7",
                "5" * 18 + "77",
                "5" * 19 + "6",
                "5" * 18 + "66",
                "5" * 18 + "36",
                "5" * 18 + "99",
                "5" * 19 + "9",
            ] * 2
        ),
    )
    suite.add(
        "13_long_run",
        "twenty_full_length_heavy_zero",
        "\n".join([
            "5" + "0" * 18 + "5",
            "3" + "0" * 18 + "6",
            "7" + "0" * 18 + "7",
            "9" + "0" * 18 + "5",
            "8" + "0" * 18 + "5",
            "6" + "0" * 18 + "3",
            "4" + "0" * 18 + "5",
            "2" + "0" * 18 + "5",
            "7" + "0" * 18 + "5",
            "3" + "0" * 18 + "5",
            "5" + "0" * 18 + "0",
            "9" + "0" * 18 + "9",
            "8" + "0" * 18 + "8",
            "7" + "0" * 18 + "1",
            "6" + "0" * 18 + "6",
            "5" + "0" * 18 + "9",
            "4" + "0" * 18 + "4",
            "3" + "0" * 18 + "3",
            "2" + "0" * 18 + "2",
            "1" + "0" * 18 + "1",
        ]),
    )

    suite.add(
        "14_extreme",
        "combined_maxima_one",
        "\n".join([
            "5" * 20,
            "9" * 20,
            "8" * 20,
            "7" * 20,
            "6" * 20,
            "5" * 18 + "99",
            "5" * 18 + "88",
            "5" * 18 + "77",
            "5" * 18 + "66",
            "5" * 18 + "36",
            "5" * 18 + "33",
            "5" * 17 + "369",
            "5" * 16 + "3377",
            "5" * 16 + "6677",
            "5" * 16 + "3677",
            "5" * 16 + "3699",
            "5" * 15 + "36779",
            "5" * 19 + "3",
            "5" * 19 + "6",
            "5" * 19 + "7",
        ]),
    )
    suite.add(
        "14_extreme",
        "combined_maxima_two",
        "\n".join([
            "78185824586267361855",
            "99999999995555555555",
            "88888888885555555555",
            "77777777775555555555",
            "66666666665555555555",
            "44444444445555555555",
            "33333333335555555555",
            "22222222225555555555",
            "11111111115555555555",
            "55555555550000000000",
            "50505050505050505050",
            "36363636365555555555",
            "77336699555555555555",
            "77733669555555555555",
            "33366677555555555555",
            "66669999777755555555",
            "99999999999999999999",
            "55555555555555555555",
            "10000000000000000005",
            "90000000000000000005",
        ]),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "5\n7\n78185824586267361855",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_endings",
        "5\r\n7\r\n78185824586267361855\r\n55555555555555555555\r\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "\n".join([
            "00000000000000000005",
            "00000000000000000007",
            "00000000000000000025",
            "00000000000000000036",
            "00000000000000000077",
            "00000000000000005555",
            "00000000000000003355",
            "00000000000000006655",
        ]),
    )
    suite.add(
        "15_envelope",
        "tabs_spaces_crlf_eof",
        "\t5 \r\n\t 7\t\r\n78185824586267361855 \t\r\n  00055555\t ",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "digit scanning and exponent parity tracking run iteratively in one pass with zero recursion",
    )
    suite.skip(
        "17_memory",
        "each case is at most 20 digits under the 10^20 limit and uses O(1) constant memory",
    )
    suite.skip(
        "18_precision",
        "exact integer prime exponents replace floating point roots and products so no rounding occurs",
    )
    suite.skip(
        "19_collision",
        "solution uses fixed scalar counters without hash tables, maps, or key-indexed buckets",
    )
    suite.skip(
        "20_heuristic_trap",
        "closed-form two-square count from prime exponents is exact with no greedy or heuristic choices",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases for SQUA_REV")


if __name__ == "__main__":
    main()
