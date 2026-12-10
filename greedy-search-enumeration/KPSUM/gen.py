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

BRUTE_LIMIT = 50000
MAX_VALUE = 10 ** 15


PREFIX_ANSWERS = [0] * (BRUTE_LIMIT + 1)


def build_prefix():
    total = 0
    position = 0
    for number in range(1, BRUTE_LIMIT + 1):
        for ch in str(number):
            digit = int(ch)
            total += digit if position % 2 == 0 else -digit
            position += 1
        PREFIX_ANSWERS[number] = total


build_prefix()


def brute(n):
    return PREFIX_ANSWERS[n]


def digit_sum_at(limit, length, position):
    if limit < 0:
        return 0
    place = 10 ** (length - position - 1)
    higher = limit // (place * 10)
    current = (limit // place) % 10
    lower = limit % place
    return higher * 45 * place + current * (current - 1) // 2 * place + current * (lower + 1)


def alt_sum(low, high, length):
    total = 0
    for position in range(length):
        count = digit_sum_at(high, length, position) - digit_sum_at(low - 1, length, position)
        total += count if position % 2 == 0 else -count
    return total


def parity_sum(low, high, length):
    last_sign = 1 if length % 2 == 1 else -1
    total = 0
    for last_digit in range(10):
        high_prefix = high // 10 - (1 if last_digit > high % 10 else 0)
        low_prefix = max(0, (low - last_digit + 9) // 10)
        if low_prefix > high_prefix:
            continue
        prefix_alt = 0
        for position in range(length - 1):
            count = digit_sum_at(high_prefix, length - 1, position) - digit_sum_at(low_prefix - 1, length - 1, position)
            prefix_alt += count if position % 2 == 0 else -count
        count = high_prefix - low_prefix + 1
        contribution = prefix_alt + last_sign * last_digit * count
        total += contribution if last_digit % 2 == 0 else -contribution
    return total


def formula(n):
    total = 0
    digits_before = 0
    for length in range(1, 17):
        low = 10 ** (length - 1)
        if n < low:
            break
        high = min(n, 10 ** length - 1)
        if length % 2 == 0:
            contribution = alt_sum(low, high, length)
        else:
            contribution = parity_sum(low, high, length)
            if low % 2 == 1:
                contribution = -contribution
        total += contribution if digits_before % 2 == 0 else -contribution
        digits_before += 9 * low * length
    return total


for check in (1, 2, 9, 10, 11, 12, 99, 100, 999, 1000, 12345, 49999):
    assert formula(check) == brute(check), check


def oracle_value(n):
    return brute(n) if n <= BRUTE_LIMIT else formula(n)


def oracle(text):
    lines = []
    for token in text.split():
        value = int(token)
        if value == 0:
            break
        lines.append(str(oracle_value(value)))
    return "\n".join(lines) + "\n"


def document(values):
    return "\n".join(str(value) for value in values) + "\n0\n"


SAMPLE = "12\n0\n"
assert oracle(SAMPLE) == "5\n"
assert oracle("1\n2\n3\n0\n") == "1\n-1\n2\n"

MAX_INPUT = document([MAX_VALUE] * 40)
MAX_OUTPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("KPSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([9]),
    document([10]),
    document([1, 2, 3, 4, 5]),
    document([10, 11, 12, 13]),
])
suite.add_many("03_boundary", [
    document([MAX_VALUE]),
    document([MAX_VALUE - 1]),
    document([10 ** 15 - 2]),
    document([10 ** 14]),
    document([10 ** 15, 1]),
    document([987654321098765]),
])
suite.add_many("04_structured", [
    document([10 ** power for power in range(1, 16)]),
    document([10 ** power - 1 for power in range(1, 16)]),
    document([10 ** power + 1 for power in range(1, 16)]),
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
])
suite.add_many("05_adversarial", [
    document([MAX_VALUE] * 20 + [1] * 20),
    document([(10 ** 15) - index for index in range(40)]),
    document([123456789012345]),
    document([999999999999999] * 40),
])


def random_block(generator, count):
    values = []
    for _ in range(count):
        roll = generator.random()
        if roll < 0.5:
            values.append(generator.randint(1, 50000))
        elif roll < 0.8:
            values.append(generator.randint(1, 10 ** 9))
        else:
            values.append(generator.randint(1, MAX_VALUE))
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=40)


def exhaustive_blocks():
    for start in range(1, 401, 40):
        yield f"g{start:04d}", document(list(range(start, start + 40)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "forty_max", MAX_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("09_max_output", "forty_long_answers",
          document([123456789012345 - index for index in range(40)]))
suite.add_many("10_format", [
    " 12 \n 0 \n",
    "12\r\n0\r\n",
    "\n\n12\n\n0\n\n",
    "12\t0\t",
])
suite.add_many("11_state", [
    document([12] * 40),
    document([1000, 1000, 12, 12] * 10),
    document([MAX_VALUE, 12] * 20),
])
suite.add_many("12_numeric", [
    document([MAX_VALUE, MAX_VALUE - 1, MAX_VALUE - 2]),
    document([999999999999998, 999999999999999, 1000000000000000]),
    document([1, MAX_VALUE]),
])
suite.add("13_long_run", "mixed_40",
          document([(index * 987654321) % MAX_VALUE + 1 for index in range(40)]))
suite.add("14_extreme", "max_alternating",
          document([MAX_VALUE if index % 2 == 0 else 1 for index in range(40)]))
suite.add("15_envelope", "no_final_zero", "12\n5\n", raw=True)
suite.add("15_envelope", "no_final_newline", "12\n5", raw=True)
suite.add("15_envelope", "tabs", "\t12\n\t5\n\t0\n")
suite.skip("16_recursion",
           "the answer is a closed-form digit sum over at most sixteen blocks, with no recursion")
suite.skip("17_memory",
           "the program keeps one 64-bit accumulator and a few scalars, far below the limit")
suite.skip("18_precision",
           "all arithmetic is exact on 64-bit integers, since the answer fits easily in range")
suite.skip("19_collision", "the digits are position-indexed arithmetic, not a hash container")
suite.skip("20_heuristic_trap",
           "every block is summed exactly by digit counting, so there is no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
