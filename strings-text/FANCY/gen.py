#!/usr/bin/env python3
import itertools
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

SAMPLE = "3\n100\n12345\n11112\n"
MAX_COUNT = 100000
MAX_LENGTH = 30


def ways(number):
    return 2 ** sum(1 for left, right in zip(number, number[1:]) if left == right)


def brute(number):
    counts = [0] * (len(number) + 1)
    counts[0] = 1
    for end in range(1, len(number) + 1):
        for start in range(end):
            if len(set(number[start:end])) == 1:
                counts[end] += counts[start]
    return counts[-1]


for length in range(1, 7):
    for digits in itertools.product("012", repeat=length):
        number = "".join(digits)
        assert ways(number) == brute(number), number


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        lines.append(str(ways(tokens[1 + index])))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n1\n8\n"


def document(numbers):
    return f"{len(numbers)}\n" + "".join(number + "\n" for number in numbers)


generator = random.Random(20261211)
MAX_INPUT = document([
    str(generator.randint(1, 9))
    + "".join(str(generator.randint(0, 9)) for _ in range(MAX_LENGTH - 1))
    for _ in range(MAX_COUNT)
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["9" * MAX_LENGTH] * MAX_COUNT)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
EXTREME = document([
    ("9" * MAX_LENGTH, "90" * 15, "0" * MAX_LENGTH,
     "123456789012345678901234567890")[index % 4]
    for index in range(MAX_COUNT)
])
EXTREME_EXPECTED = oracle(EXTREME)

suite = Suite("FANCY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["0"]),
    document(["5"]),
    document(["00"]),
    document(["111"]),
    document(["123"]),
])
suite.add_many("03_boundary", [
    document(["9"]),
    document(["9" * MAX_LENGTH]),
    document(["9" * (MAX_LENGTH - 1)]),
    document(["10" * 15]),
])
suite.add_many("04_structured", [
    document(["0123456789" * 3]),
    document(["9876543210" * 3]),
    document(["1" * MAX_LENGTH]),
    document(["112233445566778899001122334455"]),
    document(["0011" * 7 + "00"]),
])
suite.add_many("05_adversarial", [
    document(["7" * MAX_LENGTH]),
    document(["1" + "0" * (MAX_LENGTH - 1)]),
    document(["0" * 15 + "1" * 15]),
    document(["123456789" * 3 + "123"]),
])

suite.random_cases(lambda rng, count: document([
    "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(1, MAX_LENGTH)))
    for _ in range(rng.randint(1, 12))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    binary = ["".join(digits) for length in range(1, 6)
              for digits in itertools.product("01", repeat=length)]
    for index in range(0, len(binary), 15):
        yield f"b{index:03d}", document(binary[index:index + 15])
    ternary = ["".join(digits) for length in range(1, 4)
               for digits in itertools.product("012", repeat=length)]
    for index in range(0, len(ternary), 20):
        yield f"t{index:03d}", document(ternary[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 100 \n",
    "1\r\n100\r\n",
    "2\n\n100\n\n200\n",
    "2  100   200\n",
])
suite.add_many("11_state", [
    document(["100", "100", "100"]),
    document(["1234", "1234"]),
])
suite.add_many("12_numeric", [
    document(["0" * MAX_LENGTH]),
    document(["5" * MAX_LENGTH]),
])
suite.add("13_long_run", "many_max_length", document(["1" * MAX_LENGTH] * 5000))
suite.add("14_extreme", "combined_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "2\n100\n11112", raw=True)
suite.add("15_envelope", "tabs", "2\n100\t11112\n")
suite.add("15_envelope", "leading_zeros", "3\n007\n0000\n0101\n")
suite.add("15_envelope", "crlf", "2\r\n100\r\n11112\r\n")
suite.skip("16_recursion", "no recursion: one linear scan over at most 30 digits")
suite.skip("17_memory", "one 64-byte token buffer and a 64-entry power table")
suite.skip("18_precision", "the count is an exact power of two, at most 2^29")
suite.skip("19_collision", "no hashing, map or keyed structure is used")
suite.skip("20_heuristic_trap", "every adjacent equal pair is an independent choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
