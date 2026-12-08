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

LARGEST_INDEX = 8388699
LARGEST_MODULUS = 10 ** 15 - 1
LARGEST_PRIME = 999999999999989
SECOND_PRIME = 999999999999937
THIRD_PRIME = 999999999999979
BLOCK_SIZE = 32
MAX_INPUT_BYTES = 3 + 15 * (7 + 1 + 15 + 1)
MAX_OUTPUT_BYTES = 15 * (15 + 1)

SAMPLE_INPUT = "3\n5 7\n10 231\n1 1\n"
SAMPLE_OUTPUT = "1\n21\n0\n"

SMOOTH_MODULI = [
    562949953421312,
    617673396283947,
    476837158203125,
    232630513987207,
    379749833583241,
    302875106592253,
    582622237229761,
    116490258898219,
    952809757913927,
    420707233300201,
    819628286980801,
    129961739795077,
    327381934393961,
    502592611936843,
    23811286661761,
]


REMAINDER_CACHE = {}
SIGN_BIT = 1 << 63
WORD_WIDTH = 1 << 64


def wrap_int64(value):
    value &= WORD_WIDTH - 1
    return value - WORD_WIDTH if value >= SIGN_BIT else value


def cpp_remainder(value, divisor):
    remainder = abs(value) % abs(divisor)
    return -remainder if value < 0 else remainder


def factorial_remainder(factorial_index, modulus_value):
    cache_key = (factorial_index, modulus_value)
    if cache_key in REMAINDER_CACHE:
        return REMAINDER_CACHE[cache_key]
    if factorial_index <= 0:
        answer = 1
    elif modulus_value == 0:
        answer = 0
    elif modulus_value > 0 and (modulus_value - 1) * factorial_index < SIGN_BIT:
        answer = 1 % modulus_value
        low_factor = 2
        while low_factor <= factorial_index:
            high_factor = min(low_factor + BLOCK_SIZE - 1, factorial_index)
            block_product = math.prod(range(low_factor, high_factor + 1))
            answer = answer * (block_product % modulus_value) % modulus_value
            if answer == 0:
                break
            low_factor = high_factor + 1
    else:
        running_value = 1
        for factor in range(1, factorial_index + 1):
            running_value = cpp_remainder(wrap_int64(running_value * factor), modulus_value)
            if running_value == 0:
                break
        answer = running_value
    REMAINDER_CACHE[cache_key] = answer
    return answer


def oracle(text):
    tokens = [int(token) for token in text.split()]
    answers = []
    cursor = 0
    while cursor < len(tokens):
        query_count = tokens[cursor]
        cursor += 1
        for _ in range(max(0, query_count)):
            if cursor + 2 > len(tokens):
                cursor = len(tokens)
                break
            factorial_index = tokens[cursor]
            modulus_value = tokens[cursor + 1]
            cursor += 2
            answers.append(str(factorial_remainder(factorial_index, modulus_value)))
    return "\n".join(answers) + ("\n" if answers else "")


def make_input(pairs):
    return str(len(pairs)) + "\n" + "".join(
        f"{factorial_index} {modulus_value}\n"
        for factorial_index, modulus_value in pairs
    )


def smooth_modulus(rng):
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
    value = 1
    while True:
        candidate = value * rng.choice(bases) ** rng.randint(1, 3)
        if candidate >= 10 ** 15:
            break
        value = candidate
        if rng.random() < 0.4:
            break
    return max(2, value)


def make_random_block(rng, count):
    pairs = []
    for _ in range(max(1, min(count, 6))):
        style = rng.random()
        if style < 0.30:
            pairs.append((rng.randint(0, 3000), rng.randint(2, LARGEST_MODULUS)))
        elif style < 0.55:
            pairs.append((rng.randint(0, 8000), rng.randint(2, 10 ** 9)))
        elif style < 0.75:
            pairs.append((rng.randint(400000, LARGEST_INDEX), rng.choice(SMOOTH_MODULI)))
        elif style < 0.90:
            index = rng.randint(0, LARGEST_INDEX)
            pairs.append((index, rng.randint(2, max(2, index + 1))))
        else:
            pairs.append((rng.randint(0, 900000), smooth_modulus(rng)))
    return make_input(pairs)


def exhaustive_blocks():
    pairs = [
        (factorial_index, modulus_value)
        for factorial_index in range(10)
        for modulus_value in range(1, 13)
    ]
    group_size = 15
    for start in range(0, len(pairs), group_size):
        yield f"group{start // group_size:02d}", make_input(pairs[start:start + group_size])


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert factorial_remainder(5, 7) == 1
assert factorial_remainder(10, 231) == 21
assert factorial_remainder(1, 1) == 0
assert factorial_remainder(0, 1) == 1
assert factorial_remainder(0, 7) == 1
assert factorial_remainder(2, 4) == 2
assert factorial_remainder(3, 6) == 0
assert factorial_remainder(3, 12) == 6
assert factorial_remainder(20, LARGEST_PRIME) == 902008176666752
assert factorial_remainder(17, LARGEST_PRIME) == 355687428096000
assert factorial_remainder(LARGEST_INDEX, 2) == 0
assert factorial_remainder(LARGEST_INDEX, SMOOTH_MODULI[0]) == 0
assert factorial_remainder(8388699, 8388699) == 0
for probe_index in range(1, 80):
    for probe_modulus in range(1, 60):
        assert factorial_remainder(probe_index, probe_modulus) == (
            math.factorial(probe_index) % probe_modulus
        )
for probe_seed in range(300):
    probe_rng = random.Random(probe_seed)
    probe_index = probe_rng.randint(1, 900)
    probe_modulus = probe_rng.randint(1, 6000)
    assert factorial_remainder(probe_index, probe_modulus) == (
        math.factorial(probe_index) % probe_modulus
    )

suite = Suite(
    "NUMTHEO01",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=MAX_INPUT_BYTES,
    max_output_bytes=MAX_OUTPUT_BYTES,
)
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    "1\n0 5\n",
    "1\n0 1\n",
    "1\n1 2\n",
    "1\n2 2\n",
    "1\n2 4\n",
    "1\n3 9\n",
    "2\n0 7\n1 7\n",
    "3\n0 1\n1 1\n2 1\n",
    "4\n4 5\n5 6\n6 7\n7 8\n",
])
suite.add_many("03_boundary", [
    "1\n8388699 1\n",
    "1\n8388699 8388699\n",
    "1\n8388699 8388700\n",
    "1\n8388698 8388700\n",
    "1\n0 999999999999999\n",
    "1\n1 999999999999999\n",
    "2\n8388699 2\n8388699 562949953421312\n",
    "3\n0 999999999999999\n1 999999999999989\n2 999999999999937\n",
])
suite.add_many("04_structured", [
    make_input([(100, 1000)] * 15),
    make_input([(factorial_index, factorial_index + 1) for factorial_index in range(1, 16)]),
    make_input([(factorial_index, factorial_index + 1) for factorial_index in range(15, 0, -1)]),
    make_input([(50, 97), (50, 98), (51, 97), (51, 98), (52, 99), (52, 100)]),
    make_input([(1000, LARGEST_PRIME), (1000, 2), (1000, 1000003), (1000, LARGEST_MODULUS)]),
    make_input([(LARGEST_INDEX - step, 2 + step) for step in range(6)]),
    make_input([(17, LARGEST_MODULUS), (18, LARGEST_MODULUS), (19, LARGEST_MODULUS)]),
    make_input([(factorial_index, LARGEST_PRIME) for factorial_index in range(700, 715)]),
])
suite.add_many("05_adversarial", [
    make_input([(8388699, 999999999999998), (900000, 999999999999998)]),
    make_input([(8388699, 2), (8388699, 3), (8388699, 562949953421312), (8388699, 999983)]),
    make_input([(1000, 994009), (1000, 994010), (1999, 994009), (19999, 994009), (8388699, 999983)]),
    make_input([(100000, LARGEST_PRIME), (200000, SECOND_PRIME), (300000, THIRD_PRIME)]),
    make_input([(900000, 1099511627776), (900000, 617673396283947), (900000, 2)]),
])
suite.random_cases(make_random_block, seeds=32, per_seed=2)
suite.exhaustive_cases(exhaustive_blocks)
suite.add(
    "08_max_input",
    "fifteen",
    str(len(SMOOTH_MODULI))
    + "\n"
    + "".join(f"{LARGEST_INDEX} {modulus_value}\n" for modulus_value in SMOOTH_MODULI),
)
suite.add(
    "09_max_output",
    "wide",
    make_input([(factorial_index, LARGEST_PRIME) for factorial_index in range(18, 33)]),
)
suite.add_many("10_format", [
    "3\r\n5 7\r\n10 231\r\n1 1\r\n",
    "3\n\n5 7\n\n10 231\n\n1 1\n\n",
    "  3  \n  5   7  \n\t10\t231\t\n 1 1 \n",
    "\n\n3\n5 7\n10 231\n1 1\n\n\n",
    "0003\n00005 00007\n00010 00231\n00001 00001\n",
    "2\n5 7\n10 231",
    "2\n8388699 562949953421312\n10 231",
    "2\n5 7\n10 231\n1\n1 1\n",
    "1\n8388699 562949953421312\n1\n8388699 2\n",
    "2\n5 7\n10 231\n-1\n",
    "3\n5 7\n10 231\n1 1\n2\n0 9\n9 9\n-1\n",
])
suite.add_many("11_state", [
    make_input([(10, 231)] * 15),
    make_input([(5, 7), (10, 231), (1, 1)] * 5),
    make_input([(10, 231), (231, 10)] * 7 + [(0, 231)]),
    make_input([(100, LARGEST_PRIME), (100, LARGEST_MODULUS), (100, LARGEST_PRIME)]),
    make_input([(LARGEST_INDEX, 562949953421312), (LARGEST_INDEX, 2)] * 7 + [(0, 2)]),
])
suite.add_many("12_numeric", [
    make_input([(9201, LARGEST_PRIME), (9200, LARGEST_PRIME), (100000, LARGEST_PRIME), (0, LARGEST_MODULUS)]),
    make_input([(1000000, LARGEST_PRIME), (1000000, 2), (1000000, 562949953421312)]),
    make_input([(800000, LARGEST_PRIME), (800000, 1000000007), (800000, 2)]),
    make_input([(1048576, 4294967296), (1048575, 4294967296), (65536, 1099511627776)]),
])
suite.add(
    "13_long_run",
    "fifteen",
    make_input([(150000 + 500 * query_index, SECOND_PRIME) for query_index in range(15)]),
)
suite.add(
    "14_extreme",
    "worst",
    make_input([(LARGEST_INDEX, LARGEST_PRIME), (LARGEST_INDEX, 562949953421312)]),
)
suite.add_many("15_envelope", [
    make_input([(LARGEST_INDEX, LARGEST_MODULUS)]),
    make_input([(0, LARGEST_MODULUS), (1, LARGEST_MODULUS)]),
    make_input([(1000000, LARGEST_PRIME)]),
    make_input([(LARGEST_INDEX, 562949953421312)]),
    make_input([(8388699, 232630513987207)]),
])
suite.skip(
    "16_recursion",
    "The statement gives a flat list of index and modulus pairs, so no nested structure exists to recurse into.",
)
suite.add_many("17_memory", [
    make_input([(LARGEST_INDEX - index, SMOOTH_MODULI[index]) for index in range(15)]),
    make_input([(LARGEST_INDEX, SMOOTH_MODULI[14 - index]) for index in range(15)]),
    make_input([(999999, 999999999999999), (1, 999999999999999)]),
])
suite.skip(
    "18_precision",
    "Every operand is an exact integer below 10^15 and the answer is an integer remainder, so no rounding step exists.",
)
suite.add_many("19_collision", [
    make_input([(12345, LARGEST_PRIME)] * 15),
    make_input([(1000, 231)] * 15),
    make_input([(7777, LARGEST_PRIME), (7777, 562949953421312)] * 7 + [(1, 1)]),
])
suite.add_many("20_heuristic_trap", [
    make_input([(8388699, 5), (5, 8388699), (3, 8388700), (8388699, 3)]),
    make_input([(7, 2), (2, 7), (0, 9), (9, 9), (1, 1)]),
    make_input([(8388699, 10), (10, 8388699), (8388699, 6), (6, 8388699)]),
    make_input([(100, 1000), (1000, 100), (231, 10), (10, 231)]),
])

report = suite.write()
print(
    f"{report['case_count']} cases across "
    f"{len(set(case['class'] for case in report['cases']))} classes"
)
