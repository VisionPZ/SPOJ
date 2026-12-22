#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "HARANGES"
MOD = 1000000007
SAMPLE = "3\n1 2\n1 7\n12 110\n"
CUTOFF = 5000
POW10 = [10 ** index for index in range(140)]


def is_palindrome(value):
    text = str(value)
    return text == text[::-1]


PARITY_PREFIX = [0] * (CUTOFF + 1)


def build_parity_prefix():
    parity = 0
    for value in range(1, CUTOFF + 1):
        if is_palindrome(value):
            parity ^= 1
        PARITY_PREFIX[value] = parity


def brute_answer(left, right):
    counts = [0, 0]
    for position in range(left - 1, right + 1):
        counts[PARITY_PREFIX[position]] += 1
    even_count, odd_count = counts
    return (even_count * (even_count - 1) // 2 + odd_count * (odd_count - 1) // 2) % MOD


def brute_prefix_alternating(bound):
    return sum(1 if PARITY_PREFIX[value] == 0 else -1 for value in range(bound + 1))


def class_parity(digit_count):
    return 1 if digit_count == 2 else 0


def sign_sum(value):
    if value < 0:
        return 0
    return 1 if value % 2 == 0 else 0


def digit_weight_sum(value, place):
    if value < 0:
        return 0
    if place == 0:
        higher, remainder_digit = divmod(value, 10)
        partial = sum(((-1) ** digit) * digit for digit in range(remainder_digit + 1))
        return -5 * higher + partial
    remainder_digit = value % 10
    digit = (value // POW10[place]) % 10
    return digit * (1 if remainder_digit % 2 == 0 else 0)


def half_alternating_sum(start_half, end_half, half_length, odd_length, group_size):
    if start_half > end_half:
        return 0
    reversed_sum = 0
    forward_sum = 0
    for place in range(half_length):
        difference = digit_weight_sum(end_half, place) - digit_weight_sum(start_half - 1, place)
        forward_sum += POW10[place] * difference
        if odd_length:
            if place >= 1:
                reversed_sum += POW10[half_length - 1 - place] * difference
        else:
            reversed_sum += POW10[half_length - 1 - place] * difference
    sign = -1 if half_length == 1 else 1
    return sign * (group_size * forward_sum + reversed_sum)


FULL_LENGTH_CACHE = {}


def full_length_alternating(digit_count):
    if digit_count not in FULL_LENGTH_CACHE:
        half_length = (digit_count + 1) // 2
        group_size = POW10[digit_count - half_length]
        FULL_LENGTH_CACHE[digit_count] = half_alternating_sum(
            POW10[half_length - 1], POW10[half_length] - 1,
            half_length, digit_count % 2 == 1, group_size)
    return FULL_LENGTH_CACHE[digit_count]


def palindrome_of_half(half_value, digit_count):
    text = str(half_value)
    if digit_count % 2 == 0:
        return int(text + text[::-1])
    return int(text + text[-2::-1])


WINDOW_LIMIT = 2000


def count_palindromes_upto(bound):
    """Direct palindrome count in [1, bound], independent of the DP."""
    if bound <= 0:
        return 0
    text = str(bound)
    digit_count = len(text)
    total = sum(9 * 10 ** ((length - 1) // 2) for length in range(1, digit_count))
    half_length = (digit_count + 1) // 2
    high_half = int(text[:half_length])
    total += high_half - 10 ** (half_length - 1)
    if palindrome_of_half(high_half, digit_count) <= bound:
        total += 1
    return total


def window_answer(left, right):
    """Independent oracle for a narrow range at any magnitude.

    Starts from the absolute parity at left-1 (from a direct palindrome count)
    and walks the window, flipping at each palindrome.
    """
    parity = count_palindromes_upto(left - 1) & 1
    counts = [0, 0]
    for value in range(left - 1, right + 1):
        if value != left - 1 and is_palindrome(value):
            parity ^= 1
        counts[parity] += 1
    even_count, odd_count = counts
    return (even_count * (even_count - 1) // 2 + odd_count * (odd_count - 1) // 2) % MOD


def alternating_palindrome_sum(bound):
    if bound <= 0:
        return 0
    digit_count = len(str(bound))
    half_length = (digit_count + 1) // 2
    group_size = POW10[digit_count - half_length]
    odd_length = digit_count % 2 == 1
    high_half = int(str(bound)[:half_length])
    total = 0
    for length in range(1, digit_count):
        total -= (1 if class_parity(length) == 0 else -1) * full_length_alternating(length)
    top_groups = half_alternating_sum(
        POW10[half_length - 1], high_half - 1, half_length, odd_length, group_size)
    last_palindrome = palindrome_of_half(high_half, digit_count)
    sign = -1 if half_length == 1 else 1
    if high_half % 2 != 0:
        sign = -sign
    top_partial = sign * last_palindrome if last_palindrome <= bound else 0
    total -= (1 if class_parity(digit_count) == 0 else -1) * (top_groups + top_partial)
    return total


def prefix_alternating(bound):
    if bound < 0:
        return 0
    if bound == 0:
        return 1
    digit_count = len(str(bound))
    half_length = (digit_count + 1) // 2
    high_half = int(str(bound)[:half_length])
    last_palindrome = palindrome_of_half(high_half, digit_count)
    count_parity = (class_parity(digit_count)
                    ^ ((high_half - POW10[half_length - 1]) % 2)
                    ^ (1 if last_palindrome <= bound else 0))
    sign = -1 if count_parity else 1
    return sign * (bound + 1) - 2 * alternating_palindrome_sum(bound)


def answer(left, right):
    length = right - left + 2
    delta = prefix_alternating(right) - prefix_alternating(left - 2)
    return ((length * length + delta * delta - 2 * length) // 4) % MOD


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    cursor = 1
    lines = []
    for index in range(count):
        left = int(tokens[cursor])
        right = int(tokens[cursor + 1])
        cursor += 2
        if right <= CUTOFF:
            value = brute_answer(left, right)
        elif 0 <= right - left <= WINDOW_LIMIT:
            value = window_answer(left, right)
        else:
            value = answer(left, right)
        lines.append(f"Case #{index + 1}: {value}")
    return "\n".join(lines) + "\n"


def case_text(pairs):
    return f"{len(pairs)}\n" + "".join(f"{left} {right}\n" for left, right in pairs)


def random_big(rng, digits):
    low = 10 ** (digits - 1) if digits > 1 else 1
    return rng.randint(low, 10 ** digits - 1)


def random_pair(rng, digits):
    first = random_big(rng, digits)
    second = random_big(rng, digits)
    return (first, second) if first <= second else (second, first)


def random_range(rng):
    left_digits = rng.choice([1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 76, 100])
    right_digits = rng.choice([1, 2, 3, 5, 8, 13, 21, 34, 55, 76, 100])
    left = random_big(rng, left_digits)
    right = random_big(rng, right_digits)
    if left > right:
        left, right = right, left
    return left, right


def random_block(rng, per_seed):
    return case_text([random_range(rng) for _ in range(per_seed)])


def exhaustive_pairs():
    pairs = [(left, right) for left in range(1, 9) for right in range(left, 9)]
    yield "all_pairs_up_to_eight", case_text(pairs)


def pairs_with_long_answers(rng, count):
    pairs = []
    while len(pairs) < count:
        left, right = random_range(rng)
        if right <= CUTOFF:
            value = brute_answer(left, right)
        else:
            value = answer(left, right)
        if value >= 10 ** 8:
            pairs.append((left, right))
    return pairs


def main():
    build_parity_prefix()

    assert oracle(SAMPLE) == "Case #1: 1\nCase #2: 12\nCase #3: 2466\n"
    assert prefix_alternating(1234) == brute_prefix_alternating(1234)
    assert answer(12, 110) == 2466
    assert answer(1, 2) == 1

    max_input_bytes = 24244
    max_output_bytes = 2412
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=max_input_bytes,
                  max_output_bytes=max_output_bytes)

    suite.sample(SAMPLE)
    rng = random.Random(9042010)

    suite.add("02_tiny", "single", case_text([(1, 1)]))
    suite.add("02_tiny", "pair", case_text([(1, 2)]))
    suite.add("02_tiny", "same", case_text([(2, 2)]))
    suite.add("02_tiny", "singles", case_text([(1, 1), (2, 2), (3, 3), (9, 9), (10, 10), (11, 11)]))

    suite.add("03_boundary", "powers", case_text([
        (1, 10), (9, 11), (99, 101), (999, 1001), (9999, 10001)]))
    suite.add("03_boundary", "hundred_digit_edges", case_text([
        (10 ** 99 - 1, 10 ** 99), (10 ** 99, 10 ** 99 + 1),
        (10 ** 100 - 1, 10 ** 100), (10 ** 100, 10 ** 100)]))
    suite.add("03_boundary", "single_digits", case_text([(1, 9), (1, 10), (1, 11)]))

    suite.add("04_structured", "growing_blocks", case_text([
        (1, 9), (10, 99), (100, 999), (1000, 9999), (10000, 99999)]))
    suite.add("04_structured", "shrinking_blocks", case_text([
        (99999, 100000), (9999, 10000), (999, 1000), (99, 100), (9, 10)]))
    suite.add("04_structured", "all_equal", case_text([(7777, 7777)] * 20))
    suite.add("04_structured", "nested", case_text([
        (1, 10 ** 100), (2, 10 ** 100 - 1), (10 ** 50, 10 ** 51), (10 ** 99, 10 ** 100 - 1)]))
    suite.add("04_structured", "alternating", case_text([
        (1, 2), (100, 101), (1, 2), (10000, 10001), (1, 2)]))
    suite.add("04_structured", "clustered", case_text([
        (500, 520), (501, 519), (502, 518), (510, 510), (515, 516)]))

    suite.add("05_adversarial", "whole_max", case_text([(1, 10 ** 100)]))
    suite.add("05_adversarial", "top_half", case_text([(10 ** 99, 10 ** 100 - 1)]))
    suite.add("05_adversarial", "cross_boundaries", case_text([
        (10 ** 99 - 1, 10 ** 99 + 1), (10 ** 50 - 1, 10 ** 50 + 1),
        (10 ** 100 - 10 ** 50, 10 ** 100), (1, 10 ** 100 - 1)]))
    suite.add("05_adversarial", "palindrome_dense", case_text([
        (10 ** 99 + 10 ** 49 - 5, 10 ** 99 + 10 ** 49 + 5),
        (10 ** 50 + 10 ** 25 - 3, 10 ** 50 + 10 ** 25 + 3)]))

    narrow_pairs = []
    for digits in (2, 3, 4, 5, 6, 7, 9, 10, 13, 20, 34, 50, 75, 99, 100):
        half_length = (digits + 1) // 2
        smallest_half = 10 ** (half_length - 1)
        centers = [
            palindrome_of_half(smallest_half, digits),
            palindrome_of_half(smallest_half + 1, digits),
            10 ** (digits - 1),
            10 ** digits - 1,
        ]
        for center in centers:
            for offset in (-2, 0, 1):
                left = max(1, center + offset)
                right = min(10 ** 100, left + 30)
                narrow_pairs.append((left, right))
    for digits in (5, 6, 8, 11, 21, 51, 100):
        half_length = (digits + 1) // 2
        for _ in range(4):
            half = rng.randint(10 ** (half_length - 1), 10 ** half_length - 1)
            center = palindrome_of_half(half, digits)
            left = max(1, center - rng.randint(0, 5))
            right = min(10 ** 100, left + rng.randint(1, 40))
            narrow_pairs.append((left, right))
    narrow_pairs = list(dict.fromkeys(narrow_pairs))
    suite.add("05_adversarial", "narrow_boundaries", case_text(narrow_pairs))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_pairs)

    max_pairs = [(random_big(rng, 100), random_big(rng, 100)) for _ in range(120)]
    max_pairs = [(min(left, right), max(left, right)) for left, right in max_pairs]
    suite.add("08_max_input", "hundred_twenty_hundred_digit", case_text(max_pairs))

    output_pairs = pairs_with_long_answers(rng, 120)
    suite.add("09_max_output", "long_answers", case_text(output_pairs))

    suite.add("10_format", "extra_spaces", " 2 \n 1  2 \n 12\t110 \n", raw=True)
    suite.add("10_format", "carriage_returns", "1\r\n12\r\n110\r\n", raw=True)
    suite.add("10_format", "blank_lines", "\n\n2\n\n1 2\n\n12 110\n\n", raw=True)
    suite.add("10_format", "tabs_only", "1\t1\t2\t", raw=True)
    suite.add("10_format", "leading_zeros", "1\n00000000000000000012 0000000000110\n")
    suite.add("10_format", "trailing_spaces", "2\n1 2   \n12 110   \n")

    suite.add("11_state", "same_twice", case_text([(12, 110), (12, 110)]))
    suite.add("11_state", "mixed_blocks", case_text([(12, 110), (1, 7), (12, 110), (1, 7)]))
    suite.add("11_state", "repeat_many", case_text([(10 ** 49, 10 ** 50)] * 50))

    suite.add("12_numeric", "max_bound", case_text([(1, 10 ** 100 - 2)]))
    suite.add("12_numeric", "max_point", case_text([(10 ** 100, 10 ** 100)]))
    suite.add("12_numeric", "just_below_max", case_text([(1, 10 ** 100 - 1), (2, 10 ** 100 - 1)]))
    suite.add("12_numeric", "near_modulus", case_text([
        (1, 500000003), (1, 500000004), (500000000, 1000000000), (1, 1000000006)]))

    suite.add("13_long_run", "max_repeated", case_text([(10 ** 99, 10 ** 100 - 1)] * 120))

    extreme_pairs = [random_pair(rng, 100) for _ in range(120)]
    suite.add("14_extreme", "combined_maxima", case_text(extreme_pairs))

    suite.add("15_envelope", "no_trailing_newline", "1\n1 2", raw=True)
    suite.add("15_envelope", "leading_zero_left", "1\n" + "0" * 99 + "1 2\n", raw=True)
    suite.add("15_envelope", "crlf_tabs", "2\r\n\t1\t2\r\n12\t110\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n1\n\n\n12 110\n", raw=True)
    suite.add("15_envelope", "trailing_noise", "1\n1 2 \r\n\t \n", raw=True)

    suite.add("17_memory", "another_max_input", case_text(
        [random_pair(rng, 100) for _ in range(120)]))

    suite.skip("16_recursion",
               "the solution is an iterative digit scan, so the 100-digit bound creates no recursion")
    suite.skip("18_precision",
               "all arithmetic is exact integer arithmetic modulo 1000000007, with no floating point")
    suite.skip("19_collision",
               "the solution uses indexed digit arrays and no hash container, so collisions cannot occur")
    suite.skip("20_heuristic_trap",
               "the count is exact combinatorial arithmetic, with no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
