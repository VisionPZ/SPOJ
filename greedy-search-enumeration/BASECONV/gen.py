#!/usr/bin/env python3
import math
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


def parse(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    first_base = tokens[1]
    second_base = tokens[2]
    cursor = 3
    cases = []
    for _ in range(case_count):
        digit_count = tokens[cursor]
        cursor += 1
        cases.append(tokens[cursor:cursor + digit_count])
        cursor += digit_count
    return first_base, second_base, cases


def to_integer(first_base, digits):
    value = 0
    for digit in reversed(digits):
        value = value * first_base + digit
    return value


def split_digits(value, second_base):
    if value == 0:
        return [0]
    if second_base == 2:
        return [1 if bit == "1" else 0 for bit in reversed(bin(value)[2:])]
    log_base = math.log2(second_base)
    estimated = max(2, int(value.bit_length() / log_base))
    if estimated <= 40:
        digits = []
        while value > 0:
            value, remainder = divmod(value, second_base)
            digits.append(remainder)
        return digits
    half = estimated // 2
    power = second_base ** half
    high, low = divmod(value, power)
    low_digits = split_digits(low, second_base)
    low_digits.extend([0] * (half - len(low_digits)))
    return low_digits + split_digits(high, second_base)


def oracle(text):
    first_base, second_base, cases = parse(text)
    answers = []
    for digits in cases:
        target_digits = split_digits(to_integer(first_base, digits), second_base)
        answers.append(str(len(target_digits)))
        answers.append(" ".join(str(digit) for digit in target_digits))
    return "\n".join(answers) + "\n"


SAMPLE = """1 10 100
5
5 4 3 2 1
"""
SAMPLE_OUT = """3
45 23 1
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 2 3\n3\n1 0 1\n2\n1 1\n") == "2\n2 1\n2\n0 1\n"
assert oracle("1 10 10\n2\n7 3\n") == "2\n7 3\n"


def make_input(first_base, second_base, cases):
    lines = [f"{len(cases)} {first_base} {second_base}"]
    for digits in cases:
        lines.append(str(len(digits)))
        lines.append(" ".join(str(digit) for digit in digits))
    return "\n".join(lines) + "\n"


def random_digits(rng, first_base, digit_count):
    lowest = [rng.randrange(first_base) for _ in range(digit_count - 1)]
    highest = rng.randint(1, first_base - 1)
    return lowest + [highest]


def full_digits(rng, first_base, digit_count):
    body = [rng.randrange(first_base // 10 * 9, first_base) for _ in range(digit_count - 1)]
    return body + [rng.randrange(first_base // 10 * 9, first_base)]


def random_case(rng, max_digits=20):
    first_base = rng.choice([2, 3, 10, 1000, 10 ** 9])
    second_base = rng.choice([2, 3, 10, 1000, 10 ** 9])
    digits = random_digits(rng, first_base, rng.randint(2, max_digits))
    return first_base, second_base, digits


cases = []
for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    count = rng.randint(1, 4)
    first_base, second_base, _ = random_case(rng)
    cases.append((first_base, second_base,
                  [random_digits(rng, first_base, rng.randint(2, 25))
                   for _ in range(count)]))

max_input_rng = random.Random(700001)
MAX_INPUT_CASES = [full_digits(max_input_rng, 10 ** 9, 10000) for _ in range(50)]
MAX_INPUT = make_input(10 ** 9, 10 ** 9, MAX_INPUT_CASES)

output_rng = random.Random(700002)
MAX_OUTPUT_CASES = [full_digits(output_rng, 10 ** 9, 10000) for _ in range(50)]
MAX_OUTPUT = make_input(10 ** 9, 2, MAX_OUTPUT_CASES)

suite = Suite("BASECONV", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode()),
              max_output_bytes=len(oracle(MAX_OUTPUT).encode()))
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_input(2, 3, [[1, 1]]),
    make_input(2, 3, [[1]]),
    make_input(3, 2, [[1, 0]]),
    make_input(10, 10, [[1, 0]]),
    make_input(10 ** 9, 10 ** 9, [[1]]),
    make_input(2, 10 ** 9, [[1] * 60]),
])

suite.add_many("03_boundary", [
    make_input(2, 10 ** 9, [[0] * 9999 + [1]]),
    make_input(10 ** 9, 2, [[10 ** 9 - 1, 10 ** 9 - 1]]),
    make_input(10 ** 9, 10 ** 9, [[10 ** 9 - 1, 10 ** 9 - 1]]),
    make_input(2, 2, [[1] * 10000]),
    make_input(10 ** 9, 10 ** 9, [[0] * 9999 + [1]]),
    make_input(10 ** 9 - 1, 10 ** 9, [[10 ** 9 - 2] * 10000]),
])

suite.add_many("04_structured", [
    make_input(10, 2, [[1] * 64]),
    make_input(2, 10, [[0] * 63 + [1]]),
    make_input(10, 10, [[9, 8, 7, 6, 5, 4, 3, 2, 1]]),
    make_input(10, 10, [[1, 2, 3, 4, 5, 6, 7, 8, 9]]),
    make_input(10 ** 9, 10 ** 9, [[10 ** 9 - 1] * 20]),
    make_input(2, 3, [[1, 1, 1, 1, 1, 1, 1, 1]]),
    make_input(10 ** 9, 10 ** 9, [[1] * 10000]),
])

adversarial_rng = random.Random(700003)
suite.add("05_adversarial", "many_binary_digits",
          make_input(10 ** 9, 2, [random_digits(adversarial_rng, 10 ** 9, 4000)]))
suite.add("05_adversarial", "wide_base_three",
          make_input(10 ** 9, 3, [random_digits(adversarial_rng, 10 ** 9, 4000)]))

for index, (first_base, second_base, block) in enumerate(cases):
    suite.add("06_random", f"s{index:02d}", make_input(first_base, second_base, block), seed=index)


def exhaustive_cases():
    for first_base in (2, 3, 4):
        for second_base in (2, 3, 5):
            values = []
            for high in range(1, first_base):
                for low in range(first_base):
                    values.append([high, low])
            yield f"b{first_base}_{second_base}", make_input(first_base, second_base, values)


suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "fifty_by_two_thousand", MAX_INPUT)
suite.add("09_max_output", "twenty_by_five_thousand", MAX_OUTPUT)
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "  1   10   100 \n 5 \n 5 4 3 2 1 \n",
    "1\t10\t100\n5\n5\t4\t3\t2\t1\n",
    "0001 00010 00100\n0005\n0005 0004 0003 0002 0001\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    make_input(10, 2, [[1, 2, 3, 4]] * 8),
    make_input(10, 2, [[1, 2, 3, 4], [4, 3, 2, 1]] * 4),
    make_input(2, 10, [[1, 0, 1], [1, 1, 0]] * 4),
])
suite.add_many("12_numeric", [
    make_input(10 ** 9, 10 ** 9, [[10 ** 9 - 1] * 100]),
    make_input(10 ** 9, 2, [[10 ** 9 - 1] * 100]),
    make_input(2, 10 ** 9, [[1] * 10000]),
    make_input(10 ** 9, 10 ** 9, [[0] * 999 + [1]]),
])

long_rng = random.Random(700004)
suite.add("13_long_run", "twelve_by_ten_thousand_base_three",
          make_input(10 ** 9, 3, [random_digits(long_rng, 10 ** 9, 10000) for _ in range(12)]))
extreme_rng = random.Random(700005)
suite.add("14_extreme", "twenty_by_ten_thousand_base_three",
          make_input(10 ** 9, 3, [random_digits(extreme_rng, 10 ** 9, 10000) for _ in range(20)]))
suite.add_many("15_envelope", [
    SAMPLE[:-1],
    SAMPLE.replace("\n", "\r\n")[:-2],
    "1 10 100\n5\n5 4 3 2 1",
    "1\t10\t100\n5\n5\t4\t3\t2\t1\n",
    "1 10 100\n5\n0005 0004 0003 0002 0001\n",
])
suite.skip("16_recursion", "The conversion uses iterative limb loops and the statement defines no recursive structure.")
suite.add("17_memory", "ten_thousand_limbs",
          make_input(10 ** 9, 3, [random_digits(random.Random(700006), 10 ** 9, 10000)]))
suite.skip("18_precision", "All digits and bases are integers converted exactly; no floating-point quantity exists.")
suite.skip("19_collision", "The converter stores base limbs in dense arrays and never uses a hash container.")
suite.skip("20_heuristic_trap", "Base conversion is exact arithmetic with no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
