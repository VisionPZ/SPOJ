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

SAMPLE = "12345\n661232\n312\n730000000\n"


def answer(number):
    value = int(number)
    return sum(1 for digit in number if digit != "0" and value % int(digit) == 0)


def oracle(text):
    return "\n".join(str(answer(token)) for token in text.split()) + "\n"


assert oracle(SAMPLE) == "3\n3\n3\n0\n"

for value in range(1, 20000):
    text = str(value)
    for digit in range(1, 10):
        remainder = 0
        for character in text:
            remainder = (remainder * 10 + int(character)) % digit
        assert remainder == value % digit, (value, digit)


def document(numbers):
    return "".join(f"{number}\n" for number in numbers)


def legal_number(rng, length):
    return str(rng.randint(1, 9)) + "".join(
        str(rng.randint(0, 9)) for _ in range(length - 1))


generator = random.Random(20261213)
MAX_INPUT = document(legal_number(generator, 240) for _ in range(25000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document("9" * 240 for _ in range(10000))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document(legal_number(generator, 240) for _ in range(10000))
EXTREME = document(["2520" * 60] * 500 + ["1234567890" * 24] * 500)

suite = Suite("PUCMM025", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["1"]),
    document(["9"]),
    document(["10"]),
])
suite.add_many("03_boundary", [
    document(["2"]),
    document(["5"]),
    document(["1" + "0" * 240]),
    document(["1" * 240]),
    document(["9" * 240]),
])
suite.add_many("04_structured", [
    document(["1234567890" * 24]),
    document(["1023456789" * 24]),
    document(["7" * 240]),
    document(["12" * 120]),
    document(["123" * 80]),
])
suite.add_many("05_adversarial", [
    document(["1" + "0" * 239]),
    document(["7" + "3" + "0" * 238]),
    document(["2520" * 60]),
    document(["1" + "0" * 238 + "1"]),
])
suite.add_many("10_format", [
    " 12345 \n 661232 \n",
    "12345\r\n661232\r\n",
    "\n\n12345\n\n\n661232\n\n",
    "12345\t661232\n",
])

suite.random_cases(lambda rng, count: document(
    legal_number(rng, rng.randint(1, 240)) for _ in range(count)),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    numbers = [str(value) for value in range(1, 1001)]
    for index in range(0, len(numbers), 100):
        yield f"g{index:04d}", document(numbers[index:index + 100])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_long_numbers", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_nines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("11_state", [
    document(["12345", "12345"]),
    document(["661232", "312", "661232"]),
    document(["999", "999", "999"]),
])
suite.add_many("12_numeric", [
    document(["9223372036854775807"]),
    document(["18446744073709551616"]),
    document(["3" * 240]),
])
suite.add("13_long_run", "long_document", LONG_RUN)
suite.add("14_extreme", "combined_maxima", EXTREME)
suite.add("15_envelope", "no_final_newline", "12345\n661232", raw=True)
suite.add("15_envelope", "crlf_spaces", " 12345 \r\n 661232 \r\n")
suite.add("15_envelope", "leading_zeros", "00012345\n000661232\n")
suite.add("18_precision", "beyond_128_bit", document([
    "18446744073709551617",
    "340282366920938463463374607431768211457",
    "99999999999999999999999999999999999999999999999999",
]))
suite.add("20_heuristic_trap", "last_digit_and_digit_sum", document([
    "14",
    "17",
    "7777",
    "1111111",
]))
suite.skip("16_recursion", "the digit scan is a single loop with no recursion")
suite.skip("17_memory", "one line buffer of 241 digits is the entire state")
suite.skip("19_collision", "no hashing is used, only exact modular arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
