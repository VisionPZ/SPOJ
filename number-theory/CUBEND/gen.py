#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

VALID_ENDINGS = ("1", "3", "7", "9")
VALID_END_INT = (1, 3, 7, 9)


def solve_single(token: str) -> int:
    k = len(token)
    assert 1 <= k <= 10
    assert token.isdigit()
    assert token[-1] in VALID_ENDINGS
    target = int(token)
    modulus = 10 ** k
    phi = 4 * (10 ** (k - 1))
    inv_three = pow(3, -1, phi)
    root = pow(target, inv_three, modulus)
    assert 0 < root < modulus
    assert pow(root, 3, modulus) == target % modulus
    return root


def oracle(text: str) -> str:
    tokens = text.split()
    assert tokens
    count = int(tokens[0])
    assert 1 <= count <= 100
    assert len(tokens) == count + 1
    lines = []
    for token in tokens[1:]:
        ans = solve_single(token)
        out = str(ans)
        assert out == out.lstrip("0") and len(out) <= len(token)
        lines.append(out)
    return "\n".join(lines) + "\n"


def format_case(items: list[str]) -> str:
    assert 1 <= len(items) <= 100
    return f"{len(items)}\n" + "\n".join(items) + "\n"


def cube_suffix(x: int, k: int) -> str:
    mod = 10 ** k
    return str(pow(x, 3, mod)).zfill(k)


def make_full_width_inputs(count: int, seed_offset: int, min_root: int = 10 ** 9) -> list[str]:
    items = []
    val = min_root + seed_offset
    while len(items) < count:
        if val % 10 in VALID_END_INT:
            token = cube_suffix(val, 10)
            if token[-1] in VALID_ENDINGS and solve_single(token) >= min_root:
                items.append(token)
        val += 9973
        if val >= 10 ** 10:
            val = min_root + ((val - min_root) % 9973) + 1
    return items


def make_random_block(rng, per_seed: int) -> str:
    if rng.randrange(5) == 0:
        count = rng.randint(1, 100)
    else:
        count = 100
    items = []
    for _ in range(count):
        k = rng.randint(1, 10)
        if k == 1:
            items.append(rng.choice(VALID_ENDINGS))
        else:
            if rng.randrange(10) == 0:
                prefix = "0" * rng.randint(1, k - 1)
                mid = "".join(rng.choice("0123456789") for _ in range(k - 1 - len(prefix)))
            else:
                prefix = ""
                mid = "".join(rng.choice("0123456789") for _ in range(k - 1))
            items.append(prefix + mid + rng.choice(VALID_ENDINGS))
    return format_case(items)


def make_exhaustive() -> list[tuple[str, str]]:
    cases = []
    one_digit = list(VALID_ENDINGS)
    cases.append(("len1_all", format_case(one_digit)))
    two_digit = [f"{d:02d}" for d in range(100) if d % 10 in VALID_END_INT]
    cases.append(("len2_all", format_case(two_digit)))
    three_digit = [f"{d:03d}" for d in range(1000) if d % 10 in VALID_END_INT]
    for idx in range(0, len(three_digit), 100):
        chunk = three_digit[idx : idx + 100]
        cases.append((f"len3_b{idx // 100}", format_case(chunk)))
    return cases


def main() -> None:
    suite = Suite(
        "CUBEND",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=1104,
        max_output_bytes=1100,
    )

    sample_in = "4\n123\n1234567\n435621\n9876543213\n"
    expected_sample = "947\n2835223\n786941\n2916344917\n"
    assert oracle(sample_in) == expected_sample
    suite.sample(sample_in)

    suite.add("02_tiny", "single_digit_3", format_case(["3"]))
    suite.add("02_tiny", "single_digit_7", format_case(["7"]))
    suite.add("02_tiny", "two_digits_padded", format_case(["01", "03", "07", "09", "11", "13", "17", "19"]))

    suite.add("03_boundary", "min_n_len10", format_case(["0000000001"]))
    suite.add("03_boundary", "max_values_len10", format_case([
        "9999999991", "9999999993", "9999999997", "9999999999",
        "1000000001", "1000000003", "1000000007", "1000000009",
    ]))
    len_sweep = []
    for k in range(1, 11):
        len_sweep.append("0" * (k - 1) + "1")
        len_sweep.append("0" * (k - 1) + "3")
        len_sweep.append("0" * (k - 1) + "7")
        len_sweep.append("0" * (k - 1) + "9")
        len_sweep.append("9" * k)
        len_sweep.append("1" * k)
        len_sweep.append("3" * k)
        len_sweep.append("7" * k)
    suite.add("03_boundary", "lengths_1_to_10", format_case(len_sweep))

    suite.add("04_structured", "all_equal_9s", format_case(["9999999999"] * 100))
    suite.add("04_structured", "alternating_endings", format_case(
        [("123456789" + VALID_ENDINGS[i % 4]) for i in range(100)]
    ))
    palindromes = [
        "1234554321", "9876556789", "3456776543", "7654334567",
        "1020330201", "3040550403", "7080990807", "9010220109",
        "1111111111", "3333333333", "7777777777", "9999999999",
        "121", "343", "727", "989", "101", "303", "707", "909",
    ]
    suite.add("04_structured", "palindromes_and_repeats", format_case(palindromes))

    small_root_cases = [cube_suffix(x, 10) for x in [
        1, 3, 7, 9, 11, 13, 17, 19, 21, 99, 101, 333, 777, 999, 1001, 2027,
        9999, 12347, 99999, 100003, 999999, 1000007, 9999999, 10000019,
    ]]
    suite.add("05_adversarial", "small_roots_padded", format_case(small_root_cases))
    high_root_cases = [cube_suffix(10 ** 10 - d, 10) for d in [
        1, 3, 7, 9, 11, 13, 17, 19, 21, 23, 27, 29, 31, 33, 37, 39, 99, 101,
        999, 1001, 9999, 10001, 99999, 100001, 999999, 1000001, 9999999,
    ]]
    suite.add("05_adversarial", "near_1e10_roots", format_case(high_root_cases))
    fixed_points = [cube_suffix(x, k) for k in range(1, 11) for x in (1, 10 ** k - 1)]
    suite.add("05_adversarial", "fixed_points_1_and_neg1", format_case(fixed_points))

    suite.random_cases(make_random_block, seeds=32, per_seed=100)
    suite.exhaustive_cases(make_exhaustive)

    max_in_items = [str(10 ** 9 + i * 100 + VALID_END_INT[i % 4]) for i in range(100)]
    max_in_text = format_case(max_in_items)
    assert len(max_in_text.encode("utf-8")) == 1104
    suite.add("08_max_input", "max_100_len10", max_in_text)

    max_out_items = make_full_width_inputs(100, 1234567, min_root=10 ** 9)
    max_out_text = format_case(max_out_items)
    max_out_expected = oracle(max_out_text)
    assert len(max_out_expected.encode("utf-8")) == 1100
    suite.add("09_max_output", "max_100_10digit_roots", max_out_text)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  4  \n\n  123 \t\n\n\t 1234567   \n 435621\n\n   9876543213  \n\n",
        expected=oracle("4\n123\n1234567\n435621\n9876543213\n"),
    )
    suite.add(
        "10_format",
        "single_line_spaces_tabs",
        "6 1\t3  7   9\t0000000001  9999999999\n",
        expected=oracle("6\n1\n3\n7\n9\n0000000001\n9999999999\n"),
    )

    state_items = []
    pattern = ["1", "0000000001", "9999999999", "0000000003", "9876543213", "7", "123", "435621", "0000000007", "9"]
    for i in range(100):
        state_items.append(pattern[i % len(pattern)])
    suite.add("11_state", "mixed_lengths_100", format_case(state_items))

    int_boundaries = [
        2147483647, 2147483649, 2147483651, 2147483653,
        3037000499, 3037000501, 3162277661, 3162277663,
        4294967291, 4294967293, 4294967297, 4294967299,
        65537, 65539, 999999937, 1000000007, 1000000009,
        9999999967, 9999999991, 9999999993, 9999999997, 9999999999,
    ]
    suite.add("12_numeric", "int32_int64_square_boundaries", format_case([cube_suffix(x, 10) for x in int_boundaries]))
    pow10_minus = [str(10 ** k - d).zfill(k) for k in range(2, 11) for d in (1, 3, 7, 9)]
    suite.add("12_numeric", "powers_of_10_neighbors", format_case(pow10_minus))

    long_run_roots = [(8589934590 + i * 262150 + VALID_END_INT[i % 4]) for i in range(100)]
    long_run_items = [cube_suffix(r % (10 ** 10), 10) for r in long_run_roots]
    suite.add("13_long_run", "dense_bit_roots_100", format_case(long_run_items))

    extreme_items = make_full_width_inputs(100, 999999, min_root=9 * 10 ** 9)
    extreme_text = format_case(extreme_items)
    assert len(extreme_text.encode("utf-8")) == 1104
    assert len(oracle(extreme_text).encode("utf-8")) == 1100
    suite.add("14_extreme", "max_io_and_roots_ge_9e9", extreme_text)

    suite.add(
        "15_envelope",
        "crlf_and_no_trailing_nl",
        "4\r\n123\r\n1234567\r\n435621\r\n9876543213",
        expected=oracle("4\n123\n1234567\n435621\n9876543213\n"),
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_in_count_and_tokens",
        "005\n0000000001\n0000000123\n0000000027\n0000000343\n0000000729\n",
        expected=oracle("5\n0000000001\n0000000123\n0000000027\n0000000343\n0000000729\n"),
    )
    suite.add(
        "15_envelope",
        "tabs_trailing_spaces_eof",
        "03\t \r\n\t9999999999 \t\r\n  00001  \r\n1234567897",
        expected=oracle("3\n9999999999\n00001\n1234567897\n"),
        raw=True,
    )

    precision_items = [cube_suffix(9007199254740993 % (10 ** 10) + d, 10) for d in range(0, 100) if (9007199254740993 + d) % 10 in VALID_END_INT]
    precision_items += [cube_suffix(9999999999 - d * 100000000, 10) for d in range(20)]
    precision_items += [cube_suffix(1000000000 + d * 100000000 + 7, 10) for d in range(20)]
    suite.add("18_precision", "float64_and_high_digit_precision", format_case(precision_items))

    suite.skip(
        "16_recursion",
        "CUBEND processes independent decimal strings of length at most 10 with no graph, tree, or recursive input structure.",
    )
    suite.skip(
        "17_memory",
        "CUBEND handles at most 100 independent strings of at most 10 digits each, needing constant O(1) memory.",
    )
    suite.skip(
        "19_collision",
        "CUBEND computes a direct closed-form modular cube root per input string without hashing or lookup tables.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every valid digit string ending in 1, 3, 7, or 9 has a unique modular cube root modulo 10^k, leaving no heuristic choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
