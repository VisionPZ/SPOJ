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

MAX_INPUT_TARGET = 4115
MAX_OUTPUT_TARGET = 5200000


def is_jumping(value):
    digits = str(value)
    return all(abs(int(left) - int(right)) == 1 for left, right in zip(digits, digits[1:]))


def brute_numbers(limit):
    return [value for value in range(limit + 1) if is_jumping(value)]


full_level_cache = {}


def full_level_numbers(length):
    cached = full_level_cache.get(length)
    if cached is not None:
        return cached
    collected = []

    def extend(value, last_digit, remaining):
        if remaining == 0:
            collected.append(value)
            return
        if last_digit > 0:
            extend(value * 10 + last_digit - 1, last_digit - 1, remaining - 1)
        if last_digit < 9:
            extend(value * 10 + last_digit + 1, last_digit + 1, remaining - 1)

    for first_digit in range(1, 10):
        extend(first_digit, first_digit, length - 1)
    full_level_cache[length] = collected
    return collected


def ascending_numbers(limit):
    limit_text = str(limit)
    numbers = [0]
    if limit == 0:
        return numbers
    for length in range(1, len(limit_text)):
        numbers.extend(full_level_numbers(length))
    top_length = len(limit_text)
    collected = []

    def extend(value, last_digit, remaining, prefix_text):
        if remaining == 0:
            collected.append(value)
            return
        if last_digit > 0:
            digit = last_digit - 1
            child_text = prefix_text + str(digit)
            if child_text <= limit_text[:len(child_text)]:
                extend(value * 10 + digit, digit, remaining - 1, child_text)
        if last_digit < 9:
            digit = last_digit + 1
            child_text = prefix_text + str(digit)
            if child_text <= limit_text[:len(child_text)]:
                extend(value * 10 + digit, digit, remaining - 1, child_text)

    for first_digit in range(1, int(limit_text[0]) + 1):
        extend(first_digit, first_digit, top_length - 1, str(first_digit))
    numbers.extend(collected)
    return numbers


def oracle(text):
    limit = int(text.split()[0])
    numbers = ascending_numbers(limit)
    return " ".join(str(value) for value in numbers) + " \nAilafyuU\n"


def random_block(rng, count):
    spans = ((10 ** 4, 10 ** 6), (10 ** 6, 10 ** 9), (10 ** 9, 10 ** 11), (10 ** 7, 10 ** 10))
    low, high = spans[rng.randrange(len(spans))]
    return f"{rng.randint(low, high)}\n"


def exhaustive_blocks():
    for limit in range(100, 200):
        yield f"n{limit}", f"{limit}\n"


assert oracle("3\n") == "0 1 2 3 \nAilafyuU\n"
assert oracle("15\n") == "0 1 2 3 4 5 6 7 8 9 10 12 \nAilafyuU\n"
assert oracle("0\n") == "0 \nAilafyuU\n"
assert oracle("8\n") == "0 1 2 3 4 5 6 7 8 \nAilafyuU\n"
for probe in range(0, 1000):
    assert ascending_numbers(probe) == brute_numbers(probe)
for probe in (12345, 98765, 100000, 345678, 999999, 1000000):
    assert ascending_numbers(probe) == brute_numbers(probe)

suite = Suite("SDF4G", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_TARGET, max_output_bytes=MAX_OUTPUT_TARGET)
suite.sample("15\n")
suite.add_many("02_tiny", [
    "0\n", "1\n", "2\n", "3\n", "4\n", "5\n", "6\n", "7\n", "8\n", "9\n",
    "10\n", "11\n", "12\n", "13\n", "14\n", "20\n", "21\n",
])
suite.add_many("03_boundary", [
    "98\n", "99\n", "998\n", "999\n", "1000\n", "1001\n",
    "9998\n", "9999\n", "10000\n", "99999\n", "100000\n", "999999\n", "1000000\n",
])
suite.add_many("04_structured", [
    "123456789\n", "111111111\n", "121212121\n", "222222222\n", "898989898\n",
    "909090909\n", "987654321\n", "9876543210\n", "1010101010\n", "1212121212\n",
])
suite.add_many("05_adversarial", [
    "88888888\n", "99999999\n", "100000000\n", "800000000\n", "899999999\n", "989999999\n",
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "padded_limit", " " * 4096 + "1000000000000000\n")
suite.add("09_max_output", "limit", "10000000000000000\n")
suite.add_many("10_format", [
    "30\n", "  30  \n", "\n\n30\n\n", "30\r\n", "\t30\t\n", "00030\n",
    "0000000000000000030\n",
])
suite.add_many("11_state", [
    "12121212121\n", "90909090909\n", "11111111111\n", "22222222222\n",
    "898989898989\n", "98765432109\n",
])
suite.add_many("12_numeric", [
    "2147483647\n", "2147483648\n", "4294967295\n", "4294967296\n",
    "1099511627775\n", "1099511627776\n", "10000000000000\n",
])
suite.add("13_long_run", "deep_prefix", "100000000000000\n")
suite.add("14_extreme", "near_max", "999999999999999\n")
suite.add("15_envelope", "eof_no_newline", "99999999999999", raw=True)
suite.add("15_envelope", "eof_short", "98765432", raw=True)
suite.add("15_envelope", "crlf", "123456\r\n")
suite.add("15_envelope", "tabs", "\t\t987654\t\t\n")
suite.add("15_envelope", "trailing_spaces", "89898989    \n")
suite.add("15_envelope", "leading_blank_lines", "\n\n\n7777777\n")
suite.add("16_recursion", "digit_chain", "12345678901234\n")
suite.add("17_memory", "wide_level", "9999999999999\n")
suite.skip("18_precision", "The statement checks integer digit differences only, so no rounding or fractional precision exists.")
suite.skip("19_collision", "The program uses no hash table or keyed lookup, so no hash collision surface exists.")
suite.add_many("20_heuristic_trap", [
    "1098\n", "1010\n", "98989\n",
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
