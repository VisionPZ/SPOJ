#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def brute_solve_string(text: str) -> list[int]:
    length = len(text)
    answer = [0] * (length + 1)
    if length == 0:
        return answer
    answer[1] = length
    for block_len in range(1, length // 2 + 1):
        for start in range(length - 2 * block_len + 1):
            unit = text[start:start + block_len]
            repeats = 1
            pos = start + block_len
            while pos + block_len <= length and text[pos:pos + block_len] == unit:
                repeats += 1
                pos += block_len
                if repeats * block_len > answer[repeats]:
                    answer[repeats] = repeats * block_len
    return answer


def lcp_length(text: str, first: int, second: int, limit: int) -> int:
    low = 0
    high = limit
    while low < high:
        mid = (low + high + 1) >> 1
        if text[first:first + mid] == text[second:second + mid]:
            low = mid
        else:
            high = mid - 1
    return low


def lcs_length(text: str, first_end: int, second_end: int, limit: int) -> int:
    low = 0
    high = limit
    while low < high:
        mid = (low + high + 1) >> 1
        if text[first_end - mid + 1:first_end + 1] == text[second_end - mid + 1:second_end + 1]:
            low = mid
        else:
            high = mid - 1
    return low


def solve_string(text: str) -> list[int]:
    length = len(text)
    answer = [0] * (length + 1)
    if length == 0:
        return answer
    answer[1] = length
    for period in range(1, length // 2 + 1):
        best_run = 0
        grid = 0
        limit_pos = length - period
        while grid < limit_pos:
            if text[grid] != text[grid + period]:
                grid += period
                continue
            right_match = lcp_length(text, grid, grid + period, limit_pos - grid)
            left_match = lcs_length(text, grid - 1, grid + period - 1, grid) if grid > 0 else 0
            total_run = left_match + right_match
            if total_run > best_run:
                best_run = total_run
            bad_pos = grid + right_match
            grid = (bad_pos // period + 1) * period
        max_repeat = 1 + best_run // period
        if max_repeat >= 2:
            for repeat_count in range(2, max_repeat + 1):
                candidate = repeat_count * period
                if candidate > answer[repeat_count]:
                    answer[repeat_count] = candidate
    return answer


def oracle(raw_input: str) -> str:
    tokens = raw_input.split()
    test_count = int(tokens[0])
    lines = []
    for case_index in range(1, test_count + 1):
        text = tokens[case_index]
        ans = solve_string(text)
        body = " ".join(str(ans[k]) for k in range(1, len(text) + 1))
        lines.append(f"Case #{case_index}: {body}" if body else f"Case #{case_index}:")
    return "\n".join(lines) + "\n"


def format_case(strings: list[str]) -> str:
    return str(len(strings)) + "\n" + "\n".join(strings) + "\n"


def thue_morse(length: int, flip: bool = False) -> str:
    chars = []
    for index in range(length):
        bit = bin(index).count("1") & 1
        if flip:
            bit ^= 1
        chars.append("a" if bit == 0 else "b")
    return "".join(chars)


def fibonacci_word(length: int) -> str:
    prev = "a"
    curr = "ab"
    while len(curr) < length:
        prev, curr = curr, curr + prev
    return curr[:length]


def zimin_word(level: int) -> str:
    word = "a"
    for code in range(1, level):
        ch = chr(ord("a") + (code % 26))
        word = word + ch + word
    return word


def run_self_checks() -> None:
    assert oracle("2\narisetocrat\nnoonnoonnoon\n") == (
        "Case #1: 11 0 0 0 0 0 0 0 0 0 0\n"
        "Case #2: 12 8 12 0 0 0 0 0 0 0 0 0\n"
    )
    assert solve_string("a" * 12) == [0] + [(12 // x) * x for x in range(1, 13)]
    assert solve_string("ababab") == [0, 6, 4, 6, 0, 0, 0]
    assert solve_string("ababa") == [0, 5, 4, 0, 0, 0]
    rng = random.Random(123456)
    for size in range(1, 22):
        for alpha in (2, 3, 26):
            sample = "".join(chr(97 + rng.randrange(alpha)) for _ in range(size))
            assert solve_string(sample) == brute_solve_string(sample), sample


def make_random_block(rng: random.Random, count: int) -> str:
    strings = []
    mode = rng.randrange(4)
    for idx in range(count):
        if mode == 0:
            length = rng.randint(1, 30)
            alphabet = 2
        elif mode == 1:
            length = rng.randint(1, 60)
            alphabet = rng.choice((2, 3, 4))
        elif mode == 2:
            length = rng.randint(1, 120) if idx < count - 5 else rng.randint(300, 999)
            alphabet = rng.choice((2, 5, 10, 26))
        else:
            if idx % 3 == 0:
                base_len = rng.randint(1, 12)
                base = "".join(chr(97 + rng.randrange(4)) for _ in range(base_len))
                reps = rng.randint(2, 6)
                prefix = "".join(chr(97 + rng.randrange(4)) for _ in range(rng.randint(0, 5)))
                suffix = "".join(chr(97 + rng.randrange(4)) for _ in range(rng.randint(0, 5)))
                strings.append((prefix + base * reps + suffix)[:999])
                continue
            length = rng.randint(1, 80)
            alphabet = rng.randint(2, 26)
        strings.append("".join(chr(97 + rng.randrange(alphabet)) for _ in range(length)))
    return format_case(strings)


def main() -> None:
    run_self_checks()
    max_input_bytes = len("200\n") + 200 * 1000
    max_output_bytes = len(oracle(format_case(["a" * 999] * 200)).encode("utf-8"))
    suite = Suite(
        "DETECT",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("2\narisetocrat\nnoonnoonnoon\n")

    suite.add("02_tiny", "single_a", format_case(["a"]))
    suite.add("02_tiny", "single_z", format_case(["z"]))
    suite.add("02_tiny", "pairs_triples", format_case(["aa", "ab", "ba", "zz", "aaa", "aab", "aba", "abb", "abc"]))
    suite.add("02_tiny", "mixed_short", format_case(["a", "aa", "abab", "ababa", "ababab", "aabbcc", "xyzxy"]))

    suite.add("03_boundary", "one_max_all_a", format_case(["a" * 999]))
    suite.add("03_boundary", "one_max_even_998", format_case(["a" * 998]))
    suite.add("03_boundary", "one_half_lengths", format_case(["ab" * 249 + "a", "ab" * 250, "a" * 499, "a" * 500]))
    suite.add("03_boundary", "max_t_all_len_1", format_case([chr(97 + (i % 26)) for i in range(200)]))
    suite.add("03_boundary", "max_t_len_2_and_3", format_case(["aa" if i % 2 == 0 else "aba" for i in range(200)]))
    suite.add("03_boundary", "near_max_lengths", format_case(["a" * 997, "b" * 998, "c" * 999, "ab" * 499, "abc" * 333]))

    cyc26 = "".join(chr(97 + (i % 26)) for i in range(999))
    rev26 = "".join(chr(122 - (i % 26)) for i in range(999))
    sorted_runs = "".join(chr(97 + (i * 26) // 999) for i in range(999))
    reverse_runs = sorted_runs[::-1]
    suite.add("04_structured", "sorted_and_reverse", format_case([sorted_runs, reverse_runs, cyc26, rev26]))
    suite.add("04_structured", "all_equal_letters", format_case([chr(97 + i) * 999 for i in range(26)]))
    suite.add("04_structured", "alternating_patterns", format_case([
        "ab" * 499 + "a",
        "ab" * 499,
        "abc" * 333,
        "abcd" * 249 + "abc",
        "aabb" * 249 + "aab",
        "aab" * 333,
    ]))
    palindromes = [
        ("".join(chr(97 + (i % 26)) for i in range(499)) + "z" + "".join(chr(97 + (i % 26)) for i in range(499))[::-1]),
        "a" * 499 + "b" + "a" * 499,
        "ab" * 249 + "c" + "ba" * 249,
    ]
    suite.add("04_structured", "palindromes", format_case(palindromes))
    prime_periods = []
    for p in (2, 3, 5, 7, 11, 13, 17, 31, 97, 199, 331, 499):
        unit = "".join(chr(97 + ((i * 7 + p) % 26)) for i in range(p))
        prime_periods.append((unit * (999 // p + 1))[:999])
    suite.add("04_structured", "prime_periods", format_case(prime_periods))
    suite.add("04_structured", "nested_blocks", format_case([
        ("".join(chr(97 + i) * (i + 1) for i in range(26)))[:999],
        ("abcab" * 199 + "abcd")[:999],
        ("aaabbaaa" * 124 + "aaa")[:999],
        ("abba" * 249 + "abb")[:999],
    ]))

    tm999 = thue_morse(999, False)
    fib999 = fibonacci_word(999)
    zimin = zimin_word(10)[:999]
    suite.add("05_adversarial", "thue_morse", format_case([tm999, thue_morse(999, True), tm999[1:], tm999[:-1]]))
    suite.add("05_adversarial", "fibonacci_words", format_case([fib999, fib999[::-1], fib999[1:], fib999[:998]]))
    suite.add("05_adversarial", "broken_centers", format_case([
        "a" * 499 + "b" + "a" * 499,
        "a" * 498 + "b" + "a" * 500,
        "a" * 333 + "b" + "a" * 332 + "b" + "a" * 332,
        "a" * 998 + "b",
        "b" + "a" * 998,
        "b" + "a" * 997 + "b",
    ]))
    suite.add("05_adversarial", "almost_periodic", format_case([
        ("abcde" * 100) + ("abcdf" * 99) + "abcd",
        ("abab" * 125) + "c" + ("abab" * 124) + "ab",
        ("".join(chr(97 + (i % 26)) for i in range(998)) + "z"),
        ("z" + "".join(chr(97 + (i % 26)) for i in range(998))),
    ]))
    suite.add("05_adversarial", "zimin_and_doubled", format_case([
        zimin,
        zimin[::-1],
        "a" * 250 + "b" + "a" * 249 + "a" * 250 + "b" + "a" * 248,
        ("x" * 499) + "y" + ("x" * 499),
    ]))
    rng_adv = random.Random(9001)
    anti_skip = []
    for _ in range(20):
        arr = [chr(97 + rng_adv.randrange(26)) for _ in range(999)]
        anti_skip.append("".join(arr))
    suite.add("05_adversarial", "no_long_period_20", format_case(anti_skip))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    binary_small = []
    for length in range(1, 7):
        for mask in range(1 << length):
            binary_small.append("".join("b" if (mask >> bit) & 1 else "a" for bit in range(length)))
    suite.add("07_exhaustive", "binary_len_1_to_6", format_case(binary_small))

    binary_len7 = ["".join("b" if (mask >> bit) & 1 else "a" for bit in range(7)) for mask in range(128)]
    suite.add("07_exhaustive", "binary_len_7", format_case(binary_len7))

    rng_max = random.Random(77777)
    max_rand_strings = ["".join(chr(97 + rng_max.randrange(26)) for _ in range(999)) for _ in range(200)]
    suite.add("08_max_input", "max_200x999_random", format_case(max_rand_strings))
    max_mixed_strings = []
    for idx in range(200):
        if idx % 4 == 0:
            max_mixed_strings.append(cyc26)
        elif idx % 4 == 1:
            max_mixed_strings.append(thue_morse(999, idx % 8 == 1))
        elif idx % 4 == 2:
            max_mixed_strings.append(fibonacci_word(999))
        else:
            max_mixed_strings.append("a" * 499 + "b" + "a" * 499)
    suite.add("08_max_input", "max_200x999_mixed", format_case(max_mixed_strings))

    suite.add("09_max_output", "max_200x999_all_a", format_case(["a" * 999] * 200))

    fmt_blank = "3\n\narisetocrat\n\nnoonnoonnoon\n\naaaa\n"
    suite.add("10_format", "blank_lines", fmt_blank, expected=oracle(fmt_blank), raw=True)
    fmt_spaces = "  2  \n  arisetocrat  \n\tnoonnoonnoon\t\n"
    suite.add("10_format", "spaces_and_tabs", fmt_spaces, expected=oracle(fmt_spaces), raw=True)
    fmt_crlf = "002\r\narisetocrat\r\nnoonnoonnoon\r\n"
    suite.add("10_format", "crlf_leading_zeros", fmt_crlf, expected=oracle(fmt_crlf), raw=True)

    suite.add("11_state", "big_then_small_then_big", format_case([
        "a" * 999,
        "a",
        "b" * 999,
        "abc",
        "noonnoonnoon",
        "arisetocrat",
        "z" * 999,
        "xy",
    ]))
    suite.add("11_state", "repeated_identical", format_case(["noonnoonnoon"] * 10 + ["arisetocrat"] * 10))
    suite.add("11_state", "decreasing_lengths", format_case(["a" * n for n in range(200, 0, -1)]))

    suite.add("12_numeric", "composite_lengths", format_case([
        "a" * 720,
        "a" * 840,
        "a" * 960,
        "ab" * 480,
        "abc" * 320,
        "abcd" * 240,
    ]))
    suite.add("12_numeric", "prime_lengths", format_case([
        "a" * 997,
        "a" * 991,
        "a" * 509,
        "a" * 251,
        "ab" * 498 + "a",
    ]))
    suite.add("12_numeric", "exact_multiples", format_case([
        ("abcdef" * 166),
        ("abcdefg" * 142),
        ("abcdefgh" * 124),
        ("a" * 333 + "b" * 333 + "c" * 333),
    ]))

    suite.add("13_long_run", "all_thue_morse_200x999", format_case([tm999 if i % 2 == 0 else thue_morse(999, True) for i in range(200)]))
    suite.add("13_long_run", "all_broken_center_200x999", format_case(["a" * 499 + chr(98 + (i % 25)) + "a" * 499 for i in range(200)]))
    suite.add("13_long_run", "all_fibonacci_200x999", format_case([fib999 if i % 2 == 0 else fib999[::-1] for i in range(200)]))
    rng_lr = random.Random(314159)
    suite.add("13_long_run", "all_random_2_alpha_200x999", format_case(["".join("a" if rng_lr.randrange(2) == 0 else "b" for _ in range(999)) for _ in range(200)]))

    extreme_list = []
    for idx in range(200):
        if idx < 170:
            extreme_list.append(chr(97 + (idx % 26)) * 999)
        else:
            extreme_list.append("a" * 499 + "b" + "a" * 499)
    suite.add("14_extreme", "combined_max_all", format_case(extreme_list))

    env_no_nl = "2\narisetocrat\nnoonnoonnoon"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_crlf_no_nl = "2\r\narisetocrat\r\nnoonnoonnoon"
    suite.add("15_envelope", "crlf_no_trailing_newline", env_crlf_no_nl, expected=oracle(env_crlf_no_nl), raw=True)
    env_ws_mess = "\r\n  0002\t \r\n\r\n\tarisetocrat   \r\n  \r\nnoonnoonnoon\t"
    suite.add("15_envelope", "messy_envelope", env_ws_mess, expected=oracle(env_ws_mess), raw=True)
    env_big_no_nl = "1\n" + "a" * 999
    suite.add("15_envelope", "max_token_no_newline", env_big_no_nl, expected=oracle(env_big_no_nl), raw=True)

    suite.skip("16_recursion", "Input strings are flat sequences under 1000 characters with no tree, graph, or recursive structure; the solver is purely iterative.")

    mem_list = ["".join(chr(97 + ((i + j) % 26)) for j in range(999)) for i in range(200)]
    suite.add("17_memory", "max_buffer_200x999", format_case(mem_list))

    suite.skip("18_precision", "The problem asks only for exact integer substring lengths; no floating-point values, divisions, or rounding tolerances occur in the output.")

    collision_list = []
    for length in (500, 600, 700, 800, 900, 999):
        collision_list.append(thue_morse(length, False))
        collision_list.append(thue_morse(length, True))
    suite.add("19_collision", "thue_morse_antihash", format_case(collision_list))

    suite.add("20_heuristic_trap", "non_primitive_and_overlapping", format_case([
        "aaaa",
        "aaaaaa",
        "aaaaaaaa",
        "ababab",
        "abababab",
        "aabaabaabaa",
        "xyzxyzxyzxyz",
        "noonnoonnoon",
        "ababaababa",
        "aaabaabaaabaab",
    ]))
    suite.add("20_heuristic_trap", "small_vs_large_period", format_case([
        "aa" + "bcdefg" + "abababab" + "hijklm",
        "abcabcabc" + "d" + "eeeeeeee",
        "ababa" * 10 + "c" + "aa" * 20,
    ]))

    suite.write()


if __name__ == "__main__":
    main()
