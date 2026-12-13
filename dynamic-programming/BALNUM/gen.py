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

SAMPLE = "2\n1 1000\n1 9\n"
LIMIT = 10 ** 19

STATES = 3 ** 10
POW3 = [3 ** i for i in range(10)]
MAX_DIGITS = 20


def step(mask, digit):
    place = POW3[digit]
    state = mask // place % 3
    following = 1 if state != 1 else 2
    return mask + (following - state) * place


def valid(mask):
    if mask == 0:
        return False
    for digit in range(10):
        state = mask // POW3[digit] % 3
        if state == 0:
            continue
        if digit % 2 == 0:
            if state != 1:
                return False
        elif state != 2:
            return False
    return True


VALID = [valid(mask) for mask in range(STATES)]
TRANS = [[step(mask, digit) for digit in range(10)] for mask in range(STATES)]

WAYS = [[1 if VALID[mask] else 0 for mask in range(STATES)]]
for _ in range(MAX_DIGITS - 1):
    previous = WAYS[-1]
    current = [0] * STATES
    for mask in range(STATES):
        row = TRANS[mask]
        if mask == 0:
            current[mask] = previous[0] + sum(previous[row[digit]] for digit in range(1, 10))
        else:
            current[mask] = sum(previous[row[digit]] for digit in range(10))
    WAYS.append(current)


def count_up_to(limit):
    digits = [int(character) for character in str(limit)]
    total = 0
    mask = 0
    length = len(digits)
    for position, current in enumerate(digits):
        remaining = length - position - 1
        for digit in range(current):
            following = 0 if (mask == 0 and digit == 0) else step(mask, digit)
            total += WAYS[remaining][following]
        if mask != 0 or current != 0:
            mask = step(mask, current)
    if valid(mask):
        total += 1
    return total


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        position += 2
        lines.append(str(count_up_to(high) - count_up_to(low - 1)))
    return "\n".join(lines) + "\n"


def is_balanced(value):
    counts = [0] * 10
    for character in str(value):
        counts[int(character)] += 1
    return all(count == 0 or (count % 2 == 1 if digit % 2 == 0 else count % 2 == 0)
               for digit, count in enumerate(counts))


def brute_up_to(limit):
    return sum(1 for value in range(1, limit + 1) if is_balanced(value))


for probe in (0, 1, 2, 5, 10, 77, 100, 351, 1000, 6222):
    assert count_up_to(probe) == brute_up_to(probe), probe
assert oracle(SAMPLE) == "147\n4\n"


def document(pairs):
    text = f"{len(pairs)}\n"
    for low, high in pairs:
        text += f"{low} {high}\n"
    return text


MAX_LINES = [
    (1, LIMIT),
    (LIMIT, LIMIT),
    (LIMIT - 1, LIMIT),
    (1234567890123456789, 9876543210987654321),
]
MAX_INPUT = document([MAX_LINES[index % len(MAX_LINES)] for index in range(1000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT)] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BALNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 2)]),
    document([(2, 2)]),
    document([(1, 9)]),
    document([(1, 10)]),
    document([(10, 10)]),
    document([(1, 100)]),
    document([(77, 77)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(LIMIT - 2, LIMIT - 1)]),
    document([(1, LIMIT - 1)]),
    document([(9, 10)]),
])
suite.add_many("04_structured", [
    document([(1, 11), (11, 22), (22, 33), (33, 44), (1, 99)]),
    document([(1111111111, 1111111111), (2222222222, 2222222222), (3333333333, 3333333333)]),
    document([(1010101010, 1010101010), (2020202020, 2020202020),
              (1234567890, 1234567890), (9876543210, 9876543210)]),
    document([(555555555, 555555555), (666666666, 666666666), (777777777, 777777777)]),
])
suite.add_many("05_adversarial", [
    document([(1, LIMIT - 2)]),
    document([(8999999999999999999, LIMIT - 1)]),
    document([(5000000000000000000, 5000000000000000000)]),
    document([(1234567890123456789, 1234567890123456789)]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        low = rng.randint(1, LIMIT)
        high = rng.randint(low, LIMIT)
        pairs.append((low, high))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=10)


def exhaustive_blocks():
    for start in range(1, 21, 10):
        pairs = [(low, high) for low in range(start, start + 10)
                 for high in range(low, start + 10)]
        yield f"g{start:03d}", document(pairs)
    yield "singles", document([(value, value) for value in range(1, 31)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_max_document", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_range_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  1000 \n",
    "1\r\n1 1000\r\n",
    "1\n1\t1000\n",
    "2\n 1 1000 \n1   9\n",
])
suite.add_many("11_state", [
    document([(1, 1000)] * 3),
    document([(1, 1000), (1000, 1000), (1, 9), (1, 1000)]),
    document([(1000, 1000), (1, 1000)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT), (1, LIMIT)]),
    document([(LIMIT - 1, LIMIT - 1), (LIMIT - 2, LIMIT - 1)]),
    document([(LIMIT - 2, LIMIT - 2), (LIMIT - 3, LIMIT - 2)]),
])
suite.add_many("13_long_run", [
    document([(123456789, 987654321)] * 300),
    document([(1, 10 ** 18)] * 200),
])
suite.add("14_extreme", "max_width_lines", document([(LIMIT - 1, LIMIT)] * 500))
suite.add("15_envelope", "no_final_newline", "1\n1 1000", raw=True)
suite.add_many("15_envelope", [
    "2\n1 1000\n1\t9\n",
    "1\n  1   1000\n",
    "1\n1 1000   \n",
])
suite.skip("16_recursion", "B has at most 20 digits, so the digit chain is 20 levels deep and never recurses deeply")
suite.skip("17_memory", "the memo table is a fixed 59049-state array independent of the input values")
suite.skip("18_precision", "every count stays below 10^19 and fits exactly in unsigned 64-bit arithmetic")
suite.skip("19_collision", "the algorithm uses no hashing, only exact ternary digit states")
suite.skip("20_heuristic_trap", "the digit DP counts every legal number exactly, with no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
