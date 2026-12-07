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

BRUTE_LIMIT = 2_000_000
MAX_INPUT_LIMIT = 10 ** 13
MAX_OUTPUT_LIMIT = 10 ** 18


def is_jumping(value):
    digits = str(value)
    return all(abs(int(left) - int(right)) == 1 for left, right in zip(digits, digits[1:]))


def brute_numbers(limit):
    return [value for value in range(limit + 1) if is_jumping(value)]


def full_length_numbers(length):
    numbers = []

    def walk(prefix):
        if len(prefix) == length:
            numbers.append(int(prefix))
            return
        last = int(prefix[-1])
        if last > 0:
            walk(prefix + str(last - 1))
        if last < 9:
            walk(prefix + str(last + 1))

    for first in "123456789":
        walk(first)
    return numbers


def capped_length_numbers(limit_text):
    length = len(limit_text)
    numbers = []

    def walk(prefix):
        if len(prefix) == length:
            numbers.append(int(prefix))
            return
        last = int(prefix[-1])
        for digit in (last - 1, last + 1):
            if 0 <= digit <= 9:
                child = prefix + str(digit)
                if child > limit_text[:len(child)]:
                    continue
                walk(child)

    for first in "123456789":
        if first <= limit_text[0]:
            walk(first)
    return numbers


def generated_numbers(limit):
    if limit == 0:
        return [0]
    limit_text = str(limit)
    numbers = [0]
    for length in range(1, len(limit_text)):
        numbers.extend(full_length_numbers(length))
    numbers.extend(capped_length_numbers(limit_text))
    return numbers


def oracle_numbers(limit):
    if limit <= BRUTE_LIMIT:
        return brute_numbers(limit)
    return generated_numbers(limit)


def oracle(text):
    limit = int(text.split()[0])
    numbers = oracle_numbers(limit)
    return " ".join(str(value) for value in numbers) + " \nAilafyuU\n"


def random_block(rng, count):
    spans = ((10 ** 4, 10 ** 6), (10 ** 6, 10 ** 9), (10 ** 9, 10 ** 12), (10 ** 8, 10 ** 10))
    low, high = spans[rng.randrange(len(spans))]
    return f"{rng.randint(low, high)}\n"


def exhaustive_blocks():
    for limit in range(100, 200):
        yield f"n{limit}", f"{limit}\n"


assert oracle("3\n") == "0 1 2 3 \nAilafyuU\n"
assert oracle("15\n") == "0 1 2 3 4 5 6 7 8 9 10 12 \nAilafyuU\n"
assert oracle("0\n") == "0 \nAilafyuU\n"
assert oracle("8\n") == "0 1 2 3 4 5 6 7 8 \nAilafyuU\n"
for probe in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 21, 89, 98, 99, 100, 101,
              120, 999, 1000, 12345, 987654, 2000000):
    assert generated_numbers(probe) == brute_numbers(probe)

suite = Suite("SDF4G", oracle, ROOT)
suite.sample("3\n")
suite.add("01_sample", "sample2", "15\n")
suite.add_many("02_tiny", [
    "0\n", "9\n", "10\n", "11\n", "12\n", "13\n", "14\n", "20\n", "90\n",
])
suite.add_many("03_boundary", [
    "99\n", "999\n", "1000\n", "1001\n", "1000000\n", "1000000000\n",
    "10000000000\n", "100000000000\n",
])
suite.add_many("04_structured", [
    "123456789\n", "111111111\n", "121212121\n", "222222222\n", "898989898\n",
    "909090909\n", "987654321\n", "9876543210\n",
])
suite.add_many("05_adversarial", [
    "1\n", "2\n", "4\n", "5\n", "6\n", "7\n", "8\n",
])
suite.random_cases(random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "limit", f"{MAX_INPUT_LIMIT}\n")
suite.add("09_max_output", "limit", f"{MAX_OUTPUT_LIMIT}\n")
suite.add_many("10_format", [
    "30\n", "  30  \n", "\n\n30\n\n", "30\r\n", "\t30\t\n", "00030\n",
])
suite.add_many("11_state", [
    "1212121212\n", "123123123\n", "9090909090\n", "1111111111\n", "2222222222\n",
])
suite.add_many("12_numeric", [
    "2147483648\n", "4294967296\n", "1099511627776\n",
    "100000000000000\n", "10000000000000000\n",
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
