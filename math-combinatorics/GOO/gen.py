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

SAMPLE = "2\n2\n3\n"


def formula(bit_count):
    numbers = 1 << (bit_count - 1)
    return numbers, numbers + (bit_count - 1) * (numbers // 2)


def brute(bit_count):
    count = 0
    ones = 0
    for value in range(1 << (bit_count - 1), 1 << bit_count):
        count += 1
        ones += bin(value).count("1")
    return count, ones


for bit_count in range(1, 13):
    assert formula(bit_count) == brute(bit_count), bit_count


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(case_count):
        bit_count = int(tokens[position])
        position += 1
        numbers, ones = formula(bit_count)
        lines.append(f"{numbers} {ones}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2 3\n4 8\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([50] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_EXPECTED = MAX_INPUT_EXPECTED

suite = Suite("GOO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([1] * 50),
    document([50]),
    document([9, 10, 11]),
])
suite.add_many("04_structured", [
    document(list(range(1, 51))),
    document(list(range(50, 0, -1))),
    document([25] * 50),
    document([1, 1, 2, 2, 3, 3, 4, 4, 5, 5]),
    document([1 if index % 2 == 0 else 50 for index in range(50)]),
])
suite.add_many("05_adversarial", [
    document([50, 1] * 25),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 50) for _ in range(rng.randint(21, count))]),
    seeds=32, per_seed=50)


def exhaustive_blocks():
    for start in range(0, 50, 10):
        values = list(range(start + 1, start + 11))
        yield f"g{start:02d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_digit_values",
          document([10 + index % 41 for index in range(50)]))
suite.add("09_max_output", "all_fifty", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n3\r\n",
    "\n\n2\n\n1\n2\n\n",
])
suite.add("10_format", "no_final_newline", "1\n3", raw=True)
suite.add("10_format", "tabs", "2\n1\t2\n")
suite.add_many("11_state", [
    document([50, 50, 50]),
    document([1, 1, 1]),
    document([3, 2, 1, 3, 2, 1]),
])
suite.add_many("12_numeric", [
    document([49, 50]),
    document([48, 49, 50]),
])
suite.add("13_long_run", "all_forty_nine", document([49] * 50))
suite.add("14_extreme", "half_half", document([50] * 25 + [49] * 25))
suite.add("15_envelope", "trailing_space", "1\n50 \n")
suite.add("15_envelope", "leading_zero", "1\n050\n")
suite.add("15_envelope", "crlf_block", "2\r\n50\r\n1\r\n")
suite.add("15_envelope", "eof_no_newline", "1\n49", raw=True)
suite.skip("16_recursion", "no recursion: the closed form is evaluated once per case")
suite.skip("17_memory", "constant memory: a few 64-bit scalars are the whole state")
suite.skip("18_precision", "exact 64-bit integers: the largest value is below 2^54")
suite.skip("19_collision", "no hashing or keyed lookup: the answer is pure arithmetic")
suite.skip("20_heuristic_trap", "no greedy or heuristic choice: the closed form is exact")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
