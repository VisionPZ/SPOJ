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

SAMPLE = "4\n252\n525\n16884\n21347\n"


def remainder(digits, modulus):
    rest = 0
    for character in digits:
        rest = (rest * 10 + ord(character) - 48) % modulus
    return rest


def verdict(number):
    rest252 = 0
    rest525 = 0
    for character in number:
        digit = ord(character) - 48
        rest252 = (rest252 * 10 + digit) % 252
        rest525 = (rest525 * 10 + digit) % 525
    return ("Yes" if rest252 == 0 else "No") + " " + ("Yes" if rest525 == 0 else "No")


def oracle(text):
    tokens = text.split()
    return "\n".join(verdict(tokens[index + 1]) for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "Yes No\nNo Yes\nYes No\nNo No\n"

for value in range(0, 200000, 37):
    text = str(value)
    assert verdict(text) == (
        ("Yes" if value % 252 == 0 else "No") + " "
        + ("Yes" if value % 525 == 0 else "No")), value
    assert (remainder(text, 252) == 0) == (value % 252 == 0), value
    assert (remainder(text, 525) == 0) == (value % 525 == 0), value


def document(numbers):
    return f"{len(numbers)}\n" + "".join(number + "\n" for number in numbers)


def random_number(rng, length):
    return str(rng.randint(1, 9)) + "".join(rng.choices("0123456789", k=length - 1))


def divisible_number(rng, length, modulus):
    head = str(rng.randint(1, 9)) + "".join(rng.choices("0123456789", k=length - 5))
    rest = remainder(head + "0000", modulus)
    return head + f"{(modulus - rest) % modulus:04d}"


generator = random.Random(20261213)
MAX_CASES = ["1" + "0" * 50000] + [random_number(generator, 50000) for _ in range(99)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([str(6300 * (index + 1)) for index in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_CASES = [divisible_number(generator, 25000, 6300) if index % 2 == 0
              else random_number(generator, 25000) for index in range(100)]
EXTREME_CASES = []
for index in range(100):
    if index % 4 == 0:
        EXTREME_CASES.append(divisible_number(generator, 50000, 6300))
    elif index % 4 == 1:
        EXTREME_CASES.append("9" * 50000)
    elif index % 4 == 2:
        EXTREME_CASES.append(divisible_number(generator, 50000, 252))
    else:
        EXTREME_CASES.append(random_number(generator, 50000))

suite = Suite("NITT2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["1"]),
    document(["9"]),
    document(["1", "2", "3", "4", "5", "6", "7", "8", "9"]),
    document(["252", "525"]),
])
suite.add_many("03_boundary", [
    document(["251", "252", "253"]),
    document(["524", "525", "526"]),
    document(["6299", "6300", "6301"]),
    document(["1" + "0" * 50000]),
    document(["9" * 50000]),
    document(["1" + "0" * 49999, "9" * 49999]),
])
suite.add_many("04_structured", [
    document(["1" * 50000]),
    document(["1234567890" * 5000]),
    document(["9" * 25000 + "0" * 25000]),
    document([str(digit) * 1000 for digit in range(1, 10)]),
])
suite.add_many("05_adversarial", [
    document(["2" + "0" * 49999]),
    document(["1" + "0" * 49997 + "25"]),
    document(["3" + "0" * 49997 + "75"]),
    document(["36" + "0" * 49998]),
    document(["6299" + "9" * 49996]),
])


def random_block(rng, count):
    numbers = []
    for _ in range(count):
        span = rng.random()
        if span < 0.4:
            length = rng.randint(1, 12)
        elif span < 0.7:
            length = rng.randint(13, 200)
        elif span < 0.9:
            length = rng.randint(201, 2000)
        else:
            length = rng.randint(2001, 5000)
        kind = rng.random()
        if length >= 5 and kind < 0.25:
            numbers.append(divisible_number(rng, length, 252))
        elif length >= 5 and kind < 0.45:
            numbers.append(divisible_number(rng, length, 525))
        elif length >= 5 and kind < 0.6:
            numbers.append(divisible_number(rng, length, 6300))
        else:
            numbers.append(random_number(rng, length))
    return document(numbers)


suite.random_cases(random_block, seeds=32, per_seed=8)


def exhaustive_blocks():
    values = list(range(0, 1000))
    for index in range(0, len(values), 50):
        chunk = values[index:index + 50]
        yield f"b{index:03d}", document([str(value) for value in chunk])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_numbers", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 252 \n",
    "2\n\n252\n\n525\n",
    "\t2\t\n\t6300\t\n\t1\t\n",
])
suite.add_many("11_state", [
    document(["1" * 5000, "1"]),
    document(["1", "1" * 5000]),
    document(["252", "1", "6300", "5", "252", "1"]),
])
suite.add_many("12_numeric", [
    document(["1" + "0" * 50000, "1" + "0" * 49999]),
    document(["9" * 50000, "9" * 49999]),
    document([divisible_number(generator, 50000, 6300), str(6300)]),
])
suite.add("13_long_run", "hundred_long_numbers", document(LONG_CASES))
suite.add("14_extreme", "hundred_extreme_numbers", document(EXTREME_CASES))
suite.add("15_envelope", "no_final_newline", "2\n252\n525", raw=True)
suite.add("15_envelope", "leading_zeros",
          "3\n000000000000000252\n000000000000000525\n000000000000000001\n")
suite.add("15_envelope", "crlf", "2\r\n6300\r\n1\r\n")
suite.add("15_envelope", "trailing_spaces", "2 \n252   \n525\t\n")
suite.skip("16_recursion", "No recursion: each number is scanned once from left to right")
suite.skip("17_memory", "Only a fixed digit buffer and two small remainders are kept")
suite.skip("18_precision", "All arithmetic is exact integer modulo, without floating point")
suite.skip("19_collision", "No hashing is used; remainders are exact integers")
suite.add("20_heuristic_trap", "zeros_look_divisible", document(["7" + "0" * 49999]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
