#!/usr/bin/env python3
from __future__ import annotations

import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 98765431
MAX_LEN = 1005

_dp_len: list[list[list[int]]] = []
_row_sum: list[list[int]] = []
_sum_first_below: list[list[int]] = []
_sum_last_below: list[list[int]] = []


def _ensure_tables(max_len: int) -> None:
    if len(_sum_first_below) > max_len:
        return
    start_len = len(_dp_len)
    for length in range(start_len, max_len + 1):
        grid = [[0] * 10 for _ in range(10)]
        if length == 0:
            for digit in range(1, 10):
                grid[digit][digit] = 1
        else:
            prev_grid = _dp_len[length - 1]
            for end_digit in range(1, 10):
                grid[end_digit][end_digit] = 1
                for start_digit in range(end_digit - 1, 0, -1):
                    val = grid[start_digit + 1][end_digit] + prev_grid[start_digit][end_digit]
                    if val >= MOD:
                        val -= MOD
                    grid[start_digit][end_digit] = val
        _dp_len.append(grid)
        rsum = [0] * 10
        for start_digit in range(1, 10):
            total = 0
            row = grid[start_digit]
            for end_digit in range(start_digit, 10):
                total += row[end_digit]
            rsum[start_digit] = total % MOD
        _row_sum.append(rsum)
    for length in range(len(_sum_first_below), max_len + 1):
        if length == 0:
            _sum_first_below.append([0] * 10)
            _sum_last_below.append([0] * 10)
        else:
            prev_first = _sum_first_below[length - 1]
            prev_last = _sum_last_below[length - 1]
            rsum = _row_sum[length - 1]
            grid = _dp_len[length - 1]
            cur_first = [0] * 10
            cur_last = [0] * 10
            for digit in range(1, 10):
                cur_first[digit] = (prev_first[digit] + rsum[digit]) % MOD
                col_total = 0
                for start_digit in range(1, digit + 1):
                    col_total += grid[start_digit][digit]
                cur_last[digit] = (prev_last[digit] + col_total) % MOD
            _sum_first_below.append(cur_first)
            _sum_last_below.append(cur_last)


def _strip_zeros(raw: str) -> str:
    stripped = raw.lstrip("0")
    return stripped if stripped else "0"


def _count_up_to(raw: str, inclusive: bool) -> tuple[list[int], list[int]]:
    num = _strip_zeros(raw)
    if num == "0":
        return [0] * 10, [0] * 10
    length = len(num)
    _ensure_tables(length)
    first_counts = _sum_first_below[length - 1][:]
    last_counts = _sum_last_below[length - 1][:]
    first_digit = ord(num[0]) - 48
    prev_digit = 1
    valid_self = True
    for idx in range(length):
        cur_digit = ord(num[idx]) - 48
        if cur_digit < prev_digit:
            valid_self = False
            break
        remaining = length - 1 - idx
        if cur_digit > prev_digit:
            rsum = _row_sum[remaining]
            grid = _dp_len[remaining]
            for digit in range(prev_digit, cur_digit):
                if idx == 0:
                    first_counts[digit] = (first_counts[digit] + rsum[digit]) % MOD
                else:
                    first_counts[first_digit] = (first_counts[first_digit] + rsum[digit]) % MOD
                row = grid[digit]
                for end_digit in range(digit, 10):
                    last_counts[end_digit] = (last_counts[end_digit] + row[end_digit]) % MOD
        prev_digit = cur_digit
    if inclusive and valid_self:
        first_counts[first_digit] = (first_counts[first_digit] + 1) % MOD
        last_digit = ord(num[length - 1]) - 48
        last_counts[last_digit] = (last_counts[last_digit] + 1) % MOD
    return first_counts, last_counts


def solve_quad(a_val: str, b_val: str, c_val: str, d_val: str) -> int:
    _, low_last = _count_up_to(a_val, False)
    _, high_last = _count_up_to(b_val, True)
    low_first, _ = _count_up_to(c_val, False)
    high_first, _ = _count_up_to(d_val, True)
    left_last = [(high_last[digit] - low_last[digit]) % MOD for digit in range(10)]
    right_first = [(high_first[digit] - low_first[digit]) % MOD for digit in range(10)]
    suffix_right = 0
    total = 0
    for digit in range(9, 0, -1):
        suffix_right = (suffix_right + right_first[digit]) % MOD
        total = (total + left_last[digit] * suffix_right) % MOD
    return total


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    out_lines: list[str] = []
    pos = 1
    for _ in range(test_count):
        if pos + 3 >= len(tokens):
            break
        ans = solve_quad(tokens[pos], tokens[pos + 1], tokens[pos + 2], tokens[pos + 3])
        out_lines.append(str(ans))
        pos += 4
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def _is_nondec(text: str) -> bool:
    for idx in range(1, len(text)):
        if text[idx] < text[idx - 1]:
            return False
    return True


def _brute_quad(a_int: int, b_int: int, c_int: int, d_int: int) -> int:
    total = 0
    for left_val in range(a_int, b_int + 1):
        left_str = str(left_val)
        if not _is_nondec(left_str):
            continue
        for right_val in range(c_int, d_int + 1):
            if _is_nondec(left_str + str(right_val)):
                total += 1
    return total % MOD


def _self_check() -> None:
    assert solve_quad("1", "11", "1", "11") == 56
    assert _brute_quad(1, 11, 1, 11) == 56
    for left_lo, left_hi, right_lo, right_hi in (
        (1, 25, 1, 25),
        (9, 100, 10, 55),
        (12, 123, 34, 150),
        (100, 105, 1, 10),
    ):
        assert solve_quad(str(left_lo), str(left_hi), str(right_lo), str(right_hi)) == _brute_quad(
            left_lo, left_hi, right_lo, right_hi
        )


def _format_cases(quads: list[tuple[str, str, str, str]]) -> str:
    lines = [str(len(quads))]
    lines.extend(f"{a_val} {b_val} {c_val} {d_val}" for a_val, b_val, c_val, d_val in quads)
    return "\n".join(lines) + "\n"


def _cmp_num(left: str, right: str) -> int:
    if len(left) != len(right):
        return -1 if len(left) < len(right) else 1
    if left == right:
        return 0
    return -1 if left < right else 1


def _ordered_pair(first: str, second: str) -> tuple[str, str]:
    return (first, second) if _cmp_num(first, second) <= 0 else (second, first)


def _rand_digits(rng: random.Random, length: int) -> str:
    first = str(rng.randint(1, 9))
    if length == 1:
        return first
    return first + "".join(rng.choices("0123456789", k=length - 1))


def _rand_nondec(rng: random.Random, length: int) -> str:
    digits = sorted(rng.choices("123456789", k=length))
    return "".join(digits)


def _staircase(length: int) -> str:
    chars = []
    for idx in range(length):
        digit = 1 + (idx * 9) // length
        chars.append(str(digit))
    return "".join(chars)


def _decrement(raw: str) -> str:
    value = list(raw)
    idx = len(value) - 1
    while idx >= 0 and value[idx] == "0":
        value[idx] = "9"
        idx -= 1
    if idx >= 0:
        value[idx] = chr(ord(value[idx]) - 1)
    result = "".join(value).lstrip("0")
    return result if result else "0"


def _increment(raw: str) -> str:
    value = list(raw)
    idx = len(value) - 1
    carry = 1
    while idx >= 0 and carry:
        cur = ord(value[idx]) - 48 + carry
        if cur == 10:
            value[idx] = "0"
            carry = 1
        else:
            value[idx] = chr(48 + cur)
            carry = 0
        idx -= 1
    if carry:
        return "1" + "".join(value)
    return "".join(value)


def _make_random_block(rng: random.Random, count: int) -> str:
    quads: list[tuple[str, str, str, str]] = []
    for idx in range(count):
        mode = rng.randrange(5)
        if mode == 0:
            max_len = rng.randint(1, 6)
            a_val, b_val = _ordered_pair(_rand_digits(rng, rng.randint(1, max_len)), _rand_digits(rng, rng.randint(1, max_len)))
            c_val, d_val = _ordered_pair(_rand_digits(rng, rng.randint(1, max_len)), _rand_digits(rng, rng.randint(1, max_len)))
        elif mode == 1:
            len_a = rng.randint(1, 40)
            len_b = rng.randint(len_a, 80)
            len_c = rng.randint(1, 40)
            len_d = rng.randint(len_c, 80)
            a_val, b_val = _ordered_pair(_rand_nondec(rng, len_a), _rand_nondec(rng, len_b))
            c_val, d_val = _ordered_pair(_rand_nondec(rng, len_c), _rand_nondec(rng, len_d))
        elif mode == 2:
            len_x = rng.randint(1, 200)
            len_y = rng.randint(1, 200)
            x_val = _rand_nondec(rng, len_x) if idx % 2 == 0 else _rand_digits(rng, len_x)
            y_val = _rand_nondec(rng, len_y) if idx % 2 == 1 else _rand_digits(rng, len_y)
            a_val, b_val = x_val, x_val
            c_val, d_val = y_val, y_val
        elif mode == 3:
            len_x = rng.randint(10, 500)
            len_y = rng.randint(10, 500)
            a_val = _rand_nondec(rng, len_x)
            b_val = _rand_digits(rng, rng.randint(len_x, min(1000, len_x + 20)))
            c_val = _rand_nondec(rng, len_y)
            d_val = _rand_digits(rng, rng.randint(len_y, min(1000, len_y + 20)))
            a_val, b_val = _ordered_pair(a_val, b_val)
            c_val, d_val = _ordered_pair(c_val, d_val)
        else:
            a_val = _rand_digits(rng, rng.randint(1, 1000))
            b_val = _rand_digits(rng, rng.randint(1, 1000))
            c_val = _rand_digits(rng, rng.randint(1, 1000))
            d_val = _rand_digits(rng, rng.randint(1, 1000))
            a_val, b_val = _ordered_pair(a_val, b_val)
            c_val, d_val = _ordered_pair(c_val, d_val)
        quads.append((a_val, b_val, c_val, d_val))
    return _format_cases(quads)


def _find_big_answer_quads() -> list[tuple[str, str, str, str]]:
    found: list[tuple[str, str, str, str]] = []
    for length in range(10, 1001):
        high = "9" * length
        if solve_quad("1", high, "1", high) >= 10_000_000:
            found.append(("1", high, "1", high))
            if len(found) >= 1000:
                break
    if len(found) < 1000:
        for length in range(1000, 10, -1):
            low = "1" + "0" * (length - 1)
            high = "9" * length
            if solve_quad(low, high, "1", high) >= 10_000_000:
                found.append((low, high, "1", high))
                if len(found) >= 1000:
                    break
    while len(found) < 1000:
        found.append(found[0])
    return found[:1000]


def main() -> None:
    _self_check()
    _ensure_tables(MAX_LEN)
    max_input_bytes = 5 + 1000 * 4004
    max_output_bytes = 1000 * 9
    suite = Suite(
        "NONDEC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("1\n1 11 1 11\n")

    suite.add("02_tiny", "ones", _format_cases([("1", "1", "1", "1")]))
    suite.add("02_tiny", "single_order", _format_cases([
        ("1", "1", "2", "2"),
        ("2", "2", "1", "1"),
        ("9", "9", "9", "9"),
        ("1", "9", "1", "9"),
    ]))
    suite.add("02_tiny", "zero_digit_single", _format_cases([
        ("10", "10", "1", "1"),
        ("1", "1", "10", "10"),
        ("10", "10", "10", "10"),
    ]))
    suite.add("02_tiny", "two_digit_small", _format_cases([
        ("1", "12", "1", "12"),
        ("11", "19", "1", "9"),
        ("19", "22", "22", "29"),
    ]))
    suite.add("02_tiny", "disjoint_digits", _format_cases([
        ("5", "9", "1", "4"),
        ("1", "4", "5", "9"),
        ("8", "9", "8", "9"),
    ]))

    max_9 = "9" * 1000
    pow10_999 = "1" + "0" * 999
    pow10_999_m1 = "9" * 999
    ones_1000 = "1" * 1000
    suite.add("03_boundary", "powers_of_10", _format_cases([
        ("9", "10", "9", "10"),
        ("9", "11", "9", "11"),
        ("99", "100", "99", "100"),
        ("99", "101", "99", "101"),
        (pow10_999_m1, pow10_999, pow10_999_m1, pow10_999),
        (pow10_999, max_9, pow10_999, max_9),
    ]))
    suite.add("03_boundary", "full_1000_digits", _format_cases([
        ("1", max_9, "1", max_9),
        (max_9, max_9, max_9, max_9),
        ("1", "1", max_9, max_9),
        (max_9, max_9, "1", "1"),
    ]))
    suite.add("03_boundary", "ones_off_by_one", _format_cases([
        (_decrement(ones_1000), ones_1000, _decrement(ones_1000), ones_1000),
        (ones_1000, _increment(ones_1000), ones_1000, _increment(ones_1000)),
        ("1", ones_1000, ones_1000, max_9),
        ("1" * 999, "1" * 1000, "1" * 999, "1" * 1000),
    ]))
    suite.add("03_boundary", "len_999_1000_seam", _format_cases([
        ("1" * 999, "9" * 999, "1" * 999, "9" * 999),
        ("1" * 999, "1" * 1000, "1" + "0" * 999, "9" * 1000),
        ("8" * 1000, "9" * 1000, "8" * 1000, "9" * 1000),
        ("9" * 999 + "8", "9" * 1000, "1" * 999 + "2", "1" * 999 + "9"),
    ]))
    suite.add("03_boundary", "single_to_thousand", _format_cases([
        ("1", max_9, "9", "9"),
        ("1", "1", "1", max_9),
        ("5", "5", "5" * 1000, "9" * 1000),
        ("1" * 1000, "5" * 1000, "5", "5"),
    ]))

    stair_1000 = _staircase(1000)
    rev_1000 = "".join(str(9 - (idx % 9)) for idx in range(1000))
    alt_19 = "19" * 500
    alt_91 = "91" * 500
    suite.add("04_structured", "all_equal_digits", _format_cases([
        (str(d) * 1000, str(d) * 1000, str(d) * 1000, str(d) * 1000)
        for d in range(1, 10)
    ]))
    suite.add("04_structured", "staircase_and_rev", _format_cases([
        (ones_1000, stair_1000, stair_1000, max_9),
        (rev_1000, max_9, "1", rev_1000),
        (stair_1000, stair_1000, stair_1000, stair_1000),
        ("123456789" * 111 + "1", "9" * 1000, "1" * 1000, "123456789" * 111 + "1"),
    ]))
    suite.add("04_structured", "alternating", _format_cases([
        (alt_19, max_9, alt_19, max_9),
        ("1", alt_91, "1", alt_91),
        (alt_19, alt_91, alt_19, alt_91),
    ]))
    suite.add("04_structured", "trailing_zeros", _format_cases([
        ("1" + "0" * 999, "1" + "0" * 999, "1", "9"),
        ("1" + "0" * 500, "9" + "0" * 500, "1" + "0" * 500, "9" + "0" * 500),
        ("9" + "0" * 999, "9" + "9" * 999, "9" + "0" * 999, "9" * 1000),
    ]))

    suite.add("05_adversarial", "tight_stair_steps", _format_cases([
        (_decrement(stair_1000), _increment(stair_1000), _decrement(stair_1000), _increment(stair_1000)),
        ("1" * 111 + "2" * 111 + "3" * 111 + "4" * 111 + "5" * 111 + "6" * 111 + "7" * 111 + "8" * 111 + "9" * 112,
         "1" * 111 + "2" * 111 + "3" * 111 + "4" * 111 + "5" * 111 + "6" * 111 + "7" * 111 + "8" * 111 + "9" * 112,
         "1" * 999 + "9",
         "9" * 1000),
    ]))
    suite.add("05_adversarial", "drop_at_last_digit", _format_cases([
        ("1" * 999 + "0", "1" * 999 + "2", "1" * 999 + "0", "1" * 999 + "2"),
        ("1" * 500 + "5" * 499 + "4", "1" * 500 + "5" * 499 + "6", "5" * 999 + "4", "5" * 999 + "6"),
        ("9" * 999 + "8", "9" * 999 + "9", "9" * 999 + "8", "9" * 999 + "9"),
    ]))
    suite.add("05_adversarial", "drop_at_second_digit", _format_cases([
        ("21" + "9" * 998, "22" + "9" * 998, "21" + "9" * 998, "22" + "9" * 998),
        ("50" + "9" * 998, "55" + "9" * 998, "50" + "9" * 998, "55" + "9" * 998),
        ("98" + "9" * 998, "99" + "9" * 998, "98" + "9" * 998, "99" + "9" * 998),
    ]))
    suite.add("05_adversarial", "one_apart_endpoints", _format_cases([
        (stair_1000[:-1] + "8", stair_1000, stair_1000[:-1] + "8", stair_1000),
        ("1" * 999 + "1", "1" * 999 + "2", "1" * 999 + "1", "1" * 999 + "2"),
        ("5" * 1000, "5" * 1000, "4" * 999 + "9", "5" * 1000),
    ]))
    suite.add("05_adversarial", "exact_mod_wrap", _format_cases([
        ("1", str(MOD), "1", "1"),
        ("1", "1", "1", str(MOD)),
        ("1", "99999999", "1", "99999999"),
        ("1", "98765431", "1", "98765431"),
    ]))

    suite.random_cases(_make_random_block, seeds=32, per_seed=50)

    def _exhaustive() -> list[tuple[str, str]]:
        items: list[tuple[str, str]] = []
        for a_val in range(1, 4):
            for b_val in range(a_val, 4):
                quads = [
                    (str(a_val), str(b_val), str(c_val), str(d_val))
                    for c_val in range(1, 4)
                    for d_val in range(c_val, 4)
                ]
                items.append((f"ab_{a_val}_{b_val}", _format_cases(quads)))
        return items

    suite.exhaustive_cases(_exhaustive)

    rng_max = random.Random(20260808)
    max_input_quads: list[tuple[str, str, str, str]] = []
    for idx in range(1000):
        if idx % 4 == 0:
            a_val, b_val = _ordered_pair(_rand_nondec(rng_max, 1000), _rand_nondec(rng_max, 1000))
            c_val, d_val = _ordered_pair(_rand_nondec(rng_max, 1000), _rand_nondec(rng_max, 1000))
        elif idx % 4 == 1:
            a_val, b_val = _ordered_pair(_rand_digits(rng_max, 1000), _rand_digits(rng_max, 1000))
            c_val, d_val = _ordered_pair(_rand_digits(rng_max, 1000), _rand_digits(rng_max, 1000))
        elif idx % 4 == 2:
            a_val, b_val = pow10_999, max_9
            c_val, d_val = pow10_999, max_9
        else:
            a_val, b_val = _decrement(stair_1000), _increment(stair_1000)
            c_val, d_val = ones_1000, stair_1000
        max_input_quads.append((a_val, b_val, c_val, d_val))
    suite.add("08_max_input", "t1000_len1000", _format_cases(max_input_quads))

    suite.add("09_max_output", "t1000_8digits", _format_cases(_find_big_answer_quads()))

    suite.add(
        "10_format",
        "blanks_and_spaces",
        "\n  3  \n\n  1   11\t 1   11 \n\n\t1  1   1  1\n   9   9\t\t9   9   \n",
        raw=True,
        expected="56\n1\n1\n",
    )
    suite.add(
        "10_format",
        "no_trailing_newline",
        "2\n1 11 1 11\n1 9 1 9",
        raw=True,
        expected="56\n45\n",
    )

    suite.add("11_state", "repeated_same", _format_cases([("1", "11", "1", "11")] * 200))
    suite.add("11_state", "huge_then_tiny", _format_cases([
        ("1", max_9, "1", max_9),
        ("1", "1", "1", "1"),
        (ones_1000, max_9, ones_1000, max_9),
        ("10", "10", "10", "10"),
        ("1", "11", "1", "11"),
        ("1", "1", "9", "9"),
        ("9", "9", "1", "1"),
    ] * 40))

    suite.add("12_numeric", "mod_subtraction_wrap", _format_cases([
        ("1" * 100, "9" * 100, "1" * 100, "9" * 100),
        ("1" * 500, "9" * 500, "1" * 500, "9" * 500),
        ("1" * 900, "9" * 900, "1" * 900, "9" * 900),
        ("2" * 1000, "9" * 1000, "2" * 1000, "9" * 1000),
    ]))
    suite.add("12_numeric", "huge_exact_counts", _format_cases([
        ("1", max_9, "1", max_9),
        ("1" * 1000, "9" * 1000, "1" * 1000, "9" * 1000),
        ("1" * 500, "8" * 1000, "1" * 500, "8" * 1000),
    ]))
    suite.add("12_numeric", "all_zeros_inside", _format_cases([
        ("1" + "0" * 999, "1" + "0" * 999, "1" + "0" * 999, "1" + "0" * 999),
        ("1" + "0" * 998 + "1", "1" + "0" * 998 + "9", "1" + "0" * 998 + "1", "1" + "0" * 998 + "9"),
        ("5" + "0" * 999, "5" + "0" * 998 + "9", "5" + "0" * 999, "5" + "0" * 998 + "9"),
    ]))

    stair_shift = "1" * 100 + "2" * 100 + "3" * 100 + "4" * 100 + "5" * 100 + "6" * 100 + "7" * 100 + "8" * 100 + "9" * 200
    suite.add("13_long_run", "repeated_stair_1000", _format_cases([
        (ones_1000, stair_shift, stair_shift, max_9)
    ] * 1000))

    suite.add("14_extreme", "combined_max", _format_cases([
        (pow10_999, max_9, pow10_999, max_9)
    ] * 1000))

    suite.add(
        "15_envelope",
        "crlf_leading_zeros",
        "0003\r\n0001 0011 0001 0011\r\n00001\t00009\t00001\t00009 \r\n 0010 0010 0001 0009\r\n",
        raw=True,
        expected="56\n45\n0\n",
    )
    suite.add(
        "15_envelope",
        "tabs_and_eof",
        "\t2\t\r\n\t1\t1\t1\t1\t\r\n\t1\t11\t1\t11",
        raw=True,
        expected="1\n56\n",
    )

    suite.skip(
        "16_recursion",
        "Statement is a flat digit-counting DP over decimal strings up to 1000 digits with no graph, tree, or recursive input structure.",
    )
    rng_mem = random.Random(20261717)
    mem_quads: list[tuple[str, str, str, str]] = []
    for _ in range(1000):
        a_val, b_val = _ordered_pair(_rand_digits(rng_mem, 1000), _rand_digits(rng_mem, 1000))
        c_val, d_val = _ordered_pair(_rand_digits(rng_mem, 1000), _rand_digits(rng_mem, 1000))
        mem_quads.append((a_val, b_val, c_val, d_val))
    suite.add("17_memory", "max_buffer_1000x4000", _format_cases(mem_quads))
    suite.skip(
        "18_precision",
        "All outputs are exact integers modulo 98765431 with no floating point, rounding, or real-valued arithmetic in the statement.",
    )
    suite.skip(
        "19_collision",
        "The input holds fixed quadruples of decimal strings with no hash map, key lookup, or string-collision domain required.",
    )
    suite.skip(
        "20_heuristic_trap",
        "This is an exact combinatorics counting task modulo 98765431 with no optimization objective or greedy choice to mislead.",
    )

    suite.write()


if __name__ == "__main__":
    main()
