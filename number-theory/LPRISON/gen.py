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

CODE = "LPRISON"
MAX_K = 10 ** 1000
DIGIT_COUNT = 500
SAMPLE = "2\n5\n100\n"


def oracle_one(prisoners):
    low = 0
    high = 10 ** ((len(str(prisoners)) + 1) // 2)
    while low < high:
        middle = (low + high + 1) // 2
        if middle * middle <= prisoners:
            low = middle
        else:
            high = middle - 1
    root = low
    integer_part = 1 if root >= prisoners else 0
    remainder = root - integer_part * prisoners
    digits = []
    for _ in range(DIGIT_COUNT):
        remainder *= 10
        digit = 0
        while remainder >= prisoners:
            remainder -= prisoners
            digit += 1
        digits.append(digit)
    if 2 * remainder >= prisoners:
        position = DIGIT_COUNT - 1
        while position >= 0:
            digits[position] += 1
            if digits[position] < 10:
                break
            digits[position] = 0
            position -= 1
        else:
            integer_part += 1
    return str(integer_part) + "." + "".join(str(digit) for digit in digits)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    answers = [oracle_one(int(tokens[1 + index])) for index in range(count)]
    return "\n".join(answers) + "\n"


def case_text(values):
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


def random_value(rng):
    shape = rng.randrange(6)
    if shape == 0:
        length = rng.randint(1, 1000)
        return rng.randrange(10 ** (length - 1), 10 ** length)
    if shape == 1:
        side = rng.randrange(1, 10 ** 500 + 1)
        return side * side
    if shape == 2:
        side = rng.randrange(1, 10 ** 500 + 1)
        return min(MAX_K, max(1, side * side + rng.randrange(-2 * side, 2 * side + 2)))
    if shape == 3:
        length = rng.randint(1, 1000)
        return int(rng.choice("123456789") * length)
    if shape == 4:
        return rng.randrange(1, 1001)
    return MAX_K - rng.randrange(0, 10 ** 6)


def random_block(rng, per_seed):
    return case_text([random_value(rng) for _ in range(per_seed)])


assert oracle(SAMPLE) == ("0." + "4" + "0" * 499 + "\n"
                          + "0." + "1" + "0" * 499 + "\n")
assert oracle("1\n1\n") == "1." + "0" * 500 + "\n"
assert oracle("1\n" + str(MAX_K)) == "0." + "0" * 499 + "1\n"
assert oracle_one(2) == "0.5" + "0" * 499

tie_side = 2 * 10 ** 500 // 3
tie_value = 2 * tie_side * 10 ** 500 // 3
assert 2 * ((tie_side * 10 ** 500) % tie_value) == tie_value

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=100204, max_output_bytes=50300)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1\n",
    "1\n2\n",
    "1\n3\n",
    "1\n4\n",
    "4\n1\n2\n3\n4\n",
])

suite.add_many("03_boundary", [
    "1\n" + str(MAX_K) + "\n",
    "1\n" + str(MAX_K - 1) + "\n",
    "1\n" + str(10 ** 999) + "\n",
    "1\n" + str(10 ** 500) + "\n",
    "1\n" + str((10 ** 500 - 1) ** 2) + "\n",
    "1\n" + str((10 ** 500 - 1) ** 2 + 1) + "\n",
    "1\n" + str(10 ** 1000 // 2) + "\n",
])

suite.add_many("04_structured", [
    "1\n" + str(int("9" * 999)) + "\n",
    "1\n" + str(int("1" * 1000)) + "\n",
    "1\n" + str(int("8" * 1000)) + "\n",
    case_text([10 ** exponent for exponent in range(0, 1000, 10)]),
    case_text([10 ** exponent for exponent in range(990, -1, -10)]),
    case_text([int(str(digit) * length)
               for length in range(1, 20) for digit in (1, 9)]),
    "1\n" + str(int("12" * 500)) + "\n",
])

suite.add_many("05_adversarial", [
    "1\n" + str(MAX_K - 2) + "\n",
    "1\n" + str((10 ** 500 - 2) ** 2) + "\n",
    case_text([MAX_K - index for index in range(100)]),
    case_text([10 ** 999 + index for index in range(100)]),
])

for seed in range(32):
    rng = random.Random(20260300 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}a", random_block(rng, 100), seed=seed)
    suite.add("06_random", f"s{seed:02d}b", random_block(rng, 100), seed=seed)

suite.exhaustive_cases(lambda: [
    ("single_digits", case_text(list(range(1, 10)))),
    ("one_to_hundred", case_text(list(range(1, 101)))),
])

suite.add("08_max_input", "hundred_max_digits",
          case_text([int("9" * 1000) - index for index in range(100)]))

suite.add("09_max_output", "hundred_lines",
          case_text([int("3" * 999) + index for index in range(100)]))

suite.add_many("10_format", [
    "2\n\n5\n\n100\n\n",
    " 2 \n 5 \n 100 \n",
    "2\r\n5\r\n100\r\n",
    "3\n5\n5\n5\n",
])

suite.add_many("11_state", [
    case_text([7] * 100),
    case_text([1, 2, 3, 4, 5, 6, 7, 8, 9, 10] * 10),
    case_text([MAX_K, 1] * 50),
])

suite.add_many("12_numeric", [
    case_text([MAX_K, MAX_K - 1, MAX_K - 2]),
    case_text([10 ** 500, 10 ** 500 - 1, 10 ** 500 + 1]),
    case_text([2 ** 3320]),
    case_text([5 ** 430]),
    case_text([1, 2, 4, 8, 16, 25, 36, 49, 64, 81, 100]),
])

suite.add("13_long_run", "alternating_max",
          case_text([MAX_K if index % 2 == 0 else MAX_K - 1 for index in range(100)]))

suite.add("14_extreme", "max_everything", case_text([MAX_K] * 100))

suite.add("15_envelope", "no_newline", "2\n5\n100", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0005\n0100\n")
suite.add("15_envelope", "tabs", "2\t5\t100", raw=True)
suite.add("15_envelope", "trailing_spaces", "2   \n5   \n100   \n")
suite.add("15_envelope", "blank_separators", "\n\n2\n\n\n5\n\n100\n\n\n")
suite.add("15_envelope", "huge_token", "1\n" + "0" * 1000 + str(MAX_K) + "\n")
suite.add("15_envelope", "crlf_no_newline", "1\r\n5", raw=True)

suite.add("17_memory", "max_buffer",
          case_text([int("7" * 1000) - index for index in range(100)]))

suite.add_many("18_precision", [
    "1\n8\n",
    "1\n16\n",
    "1\n1024\n",
    "1\n3125\n",
    case_text([2 ** 1000, 5 ** 400, 2 ** 500 * 5 ** 500]),
    case_text([tie_value - 1, tie_value, tie_value + 1]),
])

suite.skip("16_recursion",
           "The statement has no recursive structure; the root is found by a bounded Newton loop.")
suite.skip("19_collision",
           "The solution keeps no hash container; K values are big integers compared arithmetically.")
suite.skip("20_heuristic_trap",
           "The freed count is exactly floor(sqrt K); there is no greedy or approximate choice.")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
