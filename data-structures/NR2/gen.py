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

MAXIMUM_VALUE = 10 ** 18
HIGHEST_BIT_VALUE = 1 << 59
MAXIMUM_INPUT_BYTES = 20_000_008
MAXIMUM_OUTPUT_BYTES = 20


def oracle(text):
    tokens = text.split()
    if not tokens:
        return "0\n"
    number_count = int(tokens[0])
    numbers = tokens[1:1 + number_count]
    if not numbers:
        return "0\n"
    anchor = int(numbers[0])
    answer = 0
    for token in numbers[1:]:
        answer |= anchor ^ int(token)
    return str(answer) + "\n"


def bit_reference(numbers):
    answer = 0
    for bit in range(62):
        has_zero = False
        has_one = False
        for value in numbers:
            if (value >> bit) & 1:
                has_one = True
            else:
                has_zero = True
        if has_zero and has_one:
            answer |= 1 << bit
    return answer


def brute_force(numbers):
    answer = 0
    for left in range(len(numbers)):
        for right in range(left + 1, len(numbers)):
            answer |= numbers[left] ^ numbers[right]
    return answer


def block(numbers):
    return str(len(numbers)) + "\n" + "\n".join(str(value) for value in numbers) + "\n"


def random_block(rng, count):
    return block([rng.randrange(MAXIMUM_VALUE + 1) for _ in range(count)])


def exhaustive_blocks():
    for first in range(8):
        for second in range(8):
            yield f"pair{first}{second}", block([first, second])
    for first in range(4):
        for second in range(4):
            for third in range(4):
                yield f"triple{first}{second}{third}", block([first, second, third])


assert oracle("3\n10\n15\n17\n") == "31\n"
assert bit_reference([10, 15, 17]) == 31
assert brute_force([10, 15, 17]) == 31
assert oracle(f"2\n{MAXIMUM_VALUE}\n0\n") == f"{MAXIMUM_VALUE}\n"
assert oracle("2\n0\n0\n") == "0\n"
assert oracle("3\n5\n5\n7\n") == "2\n"
assert brute_force([1, 2, 4, 8]) == 15
for probe in range(300):
    rng = random.Random(probe)
    numbers = [rng.randrange(1 << 13) for _ in range(rng.randrange(2, 8))]
    text = block(numbers)
    assert oracle(text) == str(brute_force(numbers)) + "\n"
    assert oracle(text) == str(bit_reference(numbers)) + "\n"

suite = Suite("NR2", oracle, ROOT, level=2,
              max_input_bytes=MAXIMUM_INPUT_BYTES,
              max_output_bytes=MAXIMUM_OUTPUT_BYTES)
suite.sample("3\n10\n15\n17\n")
suite.add_many("02_tiny", [
    block([1000, 1000]),
    block([1000, 1001]),
    block([5, 5, 7]),
    block([1, 2, 4, 8]),
    block([63, 63, 63]),
])
suite.add_many("03_boundary", [
    block([0, MAXIMUM_VALUE]),
    block([MAXIMUM_VALUE, MAXIMUM_VALUE - 1]),
    block([0, 1, 2, 3]),
    block([HIGHEST_BIT_VALUE, HIGHEST_BIT_VALUE - 1]),
    block([MAXIMUM_VALUE, HIGHEST_BIT_VALUE]),
])
suite.add_many("04_structured", [
    block([0] * 1000),
    block([MAXIMUM_VALUE] * 1000),
    block([MAXIMUM_VALUE if index % 2 else 0 for index in range(1000)]),
    block([1 << bit for bit in range(60)]),
    block(list(range(1000))),
])
suite.add("05_adversarial", "alternating",
          block([MAXIMUM_VALUE - 1 if index % 2 else 0 for index in range(200000)]))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million", block([MAXIMUM_VALUE] * 1000000))
suite.add("09_max_output", "wide", block([MAXIMUM_VALUE, 0]))
suite.add_many("10_format", [
    "3\r\n10\r\n15\r\n17\r\n",
    " 3  10  15  17 \n",
    "3\n\n10\n\n15\n17\n",
    "3\t10\t15\t17\n",
    "0003\n0010\n0015\n00017\n",
    "2\n7\n9",
])
suite.add_many("11_state", [
    block([0, 1] * 500),
    block([MAXIMUM_VALUE, 0] * 500),
    block(list(range(999, -1, -1))),
])
suite.add_many("12_numeric", [
    block([0, MAXIMUM_VALUE, HIGHEST_BIT_VALUE, HIGHEST_BIT_VALUE - 1]),
    block([MAXIMUM_VALUE, MAXIMUM_VALUE - 1, MAXIMUM_VALUE - 2]),
    block([1, MAXIMUM_VALUE]),
    block([HIGHEST_BIT_VALUE - 1, HIGHEST_BIT_VALUE, HIGHEST_BIT_VALUE + 1,
           MAXIMUM_VALUE - 1]),
])
long_values = [MAXIMUM_VALUE - 1] * 200000
long_values[100000] = 0
suite.add("13_long_run", "twohundred", block(long_values))
suite.add("14_extreme", "cycle",
          block([0 if index % 2 else MAXIMUM_VALUE for index in range(1000000)]))
suite.add_many("15_envelope", [
    "2\n0000000000000000000\n0000000000000000001 \n",
    " 2 \n 0 \n 2 \n",
    "2\r\n0\r\n2\r\n",
    "2\n\n\n0\n\n\n2\n",
    "2\t0\t2\n",
])
suite.skip("16_recursion",
           "The statement gives a flat list of integers, so there is no nested structure to recurse into.")
suite.add("17_memory", "zeros", block([0] * 1000000))
suite.skip("18_precision",
           "Every value is an exact integer below 10^18 and the answer is a bit mask, so no rounding step exists.")
suite.add("19_collision", "clustered",
          block([0] + [MAXIMUM_VALUE - 1] * 50000 + [1]))
suite.add_many("20_heuristic_trap", [
    block([1000, 1000, 2000]),
    block([MAXIMUM_VALUE, MAXIMUM_VALUE, 0]),
    block([HIGHEST_BIT_VALUE, HIGHEST_BIT_VALUE, 1, 0]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
