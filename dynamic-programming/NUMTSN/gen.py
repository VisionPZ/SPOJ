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

MOD = 1000000007
MAX_LEN = 51
OFFSET = MAX_LEN + 1
SPAN = 2 * MAX_LEN + 3
MAXIMUM = 10 ** 50

SAMPLE = "3\n121 4325\n432 4356\n4234 4325667\n"


def build_ways():
    ways = [[[[0, 0] for _ in range(SPAN)] for _ in range(SPAN)]
            for _ in range(MAX_LEN + 1)]
    ways[0][OFFSET][OFFSET][1] = 1
    for remaining in range(1, MAX_LEN + 1):
        previous = ways[remaining - 1]
        current = ways[remaining]
        for first in range(-MAX_LEN, MAX_LEN + 1):
            for second in range(-MAX_LEN, MAX_LEN + 1):
                for seen in range(2):
                    total = 7 * previous[first + OFFSET][second + OFFSET][seen]
                    total += previous[first + 1 + OFFSET][second + OFFSET][1]
                    total += previous[first - 1 + OFFSET][second + 1 + OFFSET][seen]
                    total += previous[first + OFFSET][second - 1 + OFFSET][seen]
                    current[first + OFFSET][second + OFFSET][seen] = total % MOD
    return ways


WAYS = build_ways()


def count_upto(value):
    text = str(value).lstrip("0") or "0"
    length = len(text)
    first = second = seen = 0
    total = 0
    for position, character in enumerate(text):
        digit = ord(character) - 48
        remaining = length - position - 1
        for smaller in range(digit):
            next_first, next_second, next_seen = first, second, seen
            if smaller == 3:
                next_first += 1
                next_seen = 1
            elif smaller == 6:
                next_first -= 1
                next_second += 1
            elif smaller == 9:
                next_second -= 1
            total += WAYS[remaining][next_first + OFFSET][next_second + OFFSET][next_seen]
        if digit == 3:
            first += 1
            seen = 1
        elif digit == 6:
            first -= 1
            second += 1
        elif digit == 9:
            second -= 1
    if first == 0 and second == 0 and seen:
        total += 1
    return total % MOD


def is_369(number):
    text = str(number)
    return text.count("3") == text.count("6") == text.count("9") >= 1


def brute(lower, upper):
    return sum(1 for number in range(lower, upper + 1) if is_369(number))


for limit in list(range(0, 2000, 13)) + [9999, 10000, 12345]:
    assert count_upto(limit) == brute(1, limit), limit
for trial in range(200):
    generator = random.Random(7000 + trial)
    lower = generator.randint(1, 3000)
    upper = generator.randint(lower, 5000)
    expected = brute(lower, upper)
    got = (count_upto(upper) - count_upto(lower - 1)) % MOD
    assert got == expected, (lower, upper, got, expected)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        lower = int(tokens[position])
        upper = int(tokens[position + 1])
        position += 2
        lines.append(str((count_upto(upper) - count_upto(lower - 1)) % MOD))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "60\n58\n207159\n"


def document(pairs):
    text = f"{len(pairs)}\n"
    for lower, upper in pairs:
        text += f"{lower} {upper}\n"
    return text


def random_pair(generator):
    upper_digits = generator.randint(1, MAX_LEN)
    if upper_digits == MAX_LEN:
        upper = MAXIMUM
    else:
        upper = generator.randint(10 ** (upper_digits - 1), 10 ** upper_digits - 1)
    lower_digits = generator.randint(1, len(str(upper)))
    lower = generator.randint(10 ** (lower_digits - 1), upper)
    return lower, upper


MAX_INPUT = document([(MAXIMUM, MAXIMUM)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

output_generator = random.Random(20261214)
output_pairs = []
while len(output_pairs) < 100:
    lower, upper = random_pair(output_generator)
    answer = (count_upto(upper) - count_upto(lower - 1)) % MOD
    if len(str(answer)) == 9:
        output_pairs.append((lower, upper))
MAX_OUTPUT = document(output_pairs)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NUMTSN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 9)]),
    document([(3, 3)]),
    document([(9, 9)]),
    document([(369, 369)]),
    document([(1, 369)]),
])
suite.add_many("03_boundary", [
    document([(1, 1), (1, 9), (9, 9), (1, 10)]),
    document([(9, 10), (10, 10), (10, 11)]),
    document([(MAXIMUM, MAXIMUM)]),
    document([(MAXIMUM - 1, MAXIMUM)]),
    document([(1, MAXIMUM)]),
    document([(10 ** 49, MAXIMUM)]),
    document([(999999999, 1000000000), (1000000000, 1000000000)]),
])
suite.add_many("04_structured", [
    document([(333333, 333333), (666666, 666666), (999999, 999999)]),
    document([(369369369, 369369369)]),
    document([(1, int("9" * 50))]),
    document([(10 ** 49, MAXIMUM - 1)]),
    document([(int("3" * 50), int("3" * 50))]),
    document([(int("369" * 16), int("963" * 16))]),
    document([(int("1234567890" * 5), int("1234567890" * 5))]),
])
suite.add_many("05_adversarial", [
    document([(2, MAXIMUM - 1)]),
    document([(MAXIMUM - 1, MAXIMUM - 1)]),
    document([(int("9" * 49), MAXIMUM)]),
    document([(1, MAXIMUM), (MAXIMUM - 1, MAXIMUM)]),
])

suite.random_cases(lambda generator, count: document(
    [random_pair(generator) for _ in range(4)]), seeds=32, per_seed=4)


def exhaustive_blocks():
    pairs = [(lower, upper) for lower in range(1, 16) for upper in range(lower, 16)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_maximum_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_wide_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 121  4325 \n\t432\t4356\n4234 4325667 \n",
    "3\r\n121 4325\r\n432 4356\r\n4234 4325667\r\n",
    "1\n000121 004325\n",
    "2\n\n121 4325\n\n432 4356\n",
])
suite.add_many("11_state", [
    document([(121, 4325), (121, 4325), (432, 4356)]),
    document([(432, 4356), (121, 4325)]),
    document([(4234, 4325667), (4234, 4325667), (4234, 4325667)]),
])
suite.add_many("12_numeric", [
    document([(MOD - 1, MOD)]),
    document([(MOD, MOD + 1)]),
    document([(MAXIMUM - 1, MAXIMUM), (MAXIMUM - 2, MAXIMUM - 1)]),
    document([(10 ** 49, 10 ** 49)]),
    document([(int("9" * 49), int("9" * 49) + 1)]),
])
suite.add("13_long_run", "hundred_full_ranges", document([(1, MAXIMUM)] * 100))
suite.add("14_extreme", "hundred_top_ranges",
          document([(MAXIMUM - offset, MAXIMUM) for offset in range(100, 0, -1)]))
suite.add("15_envelope", "no_final_newline", "1\n1 1000", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t1000\n")
suite.skip("16_recursion", "the digit DP is an iterative 51-step loop with no recursion at all")
suite.skip("17_memory", "the whole state is a five megabyte lookup table and four counters")
suite.add_many("18_precision", [
    document([(1, MAXIMUM), (10 ** 49, MAXIMUM - 1)]),
    document([(3, int("9" * 50))]),
    document([(int("9" * 49), int("9" * 50))]),
])
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in this arithmetic DP")
suite.add_many("20_heuristic_trap", [
    document([(360, 370)]),
    document([(300, 400)]),
    document([(1, 1000)]),
    document([(1, 999)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
