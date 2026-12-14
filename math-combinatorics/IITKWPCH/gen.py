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

SAMPLE = "4\n2\n12 13\n3\n10 12 24\n3\n5 6 7\n4\n10 11 211 3\n"


def token_mask(token):
    if token[0] == "0":
        token = token.lstrip("0") or "0"
    mask = 0
    for digit in set(token):
        mask |= 1 << (ord(digit) - 48)
    return mask


def count_answer(counts, n):
    total = n * (n - 1) // 2
    disjoint = counts[0] * (counts[0] - 1) // 2
    for first in range(1024):
        if counts[first] == 0:
            continue
        for second in range(first + 1, 1024):
            if (first & second) == 0:
                disjoint += counts[first] * counts[second]
    return total - disjoint


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(test_count):
        n = int(tokens[position])
        position += 1
        counts = [0] * 1024
        end = position + n
        while position < end:
            counts[token_mask(tokens[position])] += 1
            position += 1
        lines.append(str(count_answer(counts, n)))
    return "\n".join(lines) + "\n"


def brute(values):
    pairs = 0
    for i in range(len(values)):
        left = set(str(values[i]))
        for j in range(i + 1, len(values)):
            if left & set(str(values[j])):
                pairs += 1
    return pairs


def mask_answer(values):
    counts = [0] * 1024
    for value in values:
        counts[token_mask(str(value))] += 1
    return count_answer(counts, len(values))


for trial in range(300):
    generator = random.Random(4100 + trial)
    values = [generator.randint(1, 10 ** generator.randint(1, 18))
              for _ in range(generator.randint(1, 12))]
    assert mask_answer(values) == brute(values), values


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def mask_value(mask):
    digits = [str(digit) for digit in range(9, -1, -1) if mask >> digit & 1]
    return int("".join(digits))


assert oracle(SAMPLE) == "1\n2\n0\n3\n"

generator = random.Random(20261214)
MAX_INPUT = document([
    [generator.randint(1, 10 ** 18) for _ in range(1000000)],
    [generator.randint(1, 10 ** 18) for _ in range(1000000)],
])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] * 1000000 for _ in range(7)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("IITKWPCH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1\n5\n",
    "1\n2\n10 20\n",
    "1\n2\n10 11\n",
    "1\n2\n1 1000000000000000000\n",
    "1\n2\n7 7\n",
    "1\n1\n1000000000000000000\n",
])
suite.add_many("03_boundary", [
    "1\n2\n1000000000000000000 999999999999999999\n",
    "1\n2\n999999999999999999 1\n",
    "1\n2\n100000000000000000 1000000000000000000\n",
    "1\n2\n9 10\n",
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[5] * 1000]),
    document([[12, 34] * 500]),
])
suite.add_many("05_adversarial", [
    document([[1] * 100000]),
    document([[value % 9 + 1 for value in range(100000)]]),
    document([[1023456789] * 1000]),
    document([[mask_value(mask) for mask in range(2, 1024)]]),
])

suite.random_cases(lambda rng, count: document([
    [rng.randint(1, 10 ** 18) for _ in range(rng.randint(1, 2000))]
    for _ in range(rng.randint(1, 4))
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    values = [1, 2, 10, 11, 12, 20, 21, 22, 100, 101, 110, 111, 999,
              1000000000000000000]
    cases = [[left, right] for left in values for right in values if left < right]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "seven_full_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "\n\n1\n\n3\n\n1 2 3\n\n",
    "2\n2\n12 13\n2\n10 21\n",
])
suite.add_many("11_state", [
    document([[12, 13], [12, 13]]),
    document([[12, 13], [10, 20]]),
    document([[7] * 100, [8] * 100]),
])
suite.add_many("12_numeric", [
    document([[1234567890] * 100000]),
    document([[1000000000000000000, 1000000000000000000]]),
    document([[999999999999999999, 1000000000000000000, 555555555555555555]]),
    document([[9, 99, 999, 9999, 99999]]),
])
suite.add("13_long_run", "million_sevens", document([[7] * 1000000]))
suite.add("14_extreme", "seven_cases", document([
    [generator.randint(1, 10 ** 18) for _ in range(20000)] for _ in range(7)
]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "1\n3\n1\t2\t3\n",
    "1\n3\n007 70 1\n",
    "1 \n2 \n12 13 \n",
    "  2 \n 3 \n 10  11  12 \n 2 \n 20 30 \n",
])
suite.skip("16_recursion", "the algorithm is a loop over 1024 masks with no recursion at all")
suite.skip("17_memory", "the whole state is 1024 counters plus a 64 KiB input buffer")
suite.skip("18_precision", "all arithmetic is exact 64-bit integers bounded by 5e11")
suite.skip("19_collision", "no hashing is used, digits are indexed by bit position")
suite.add_many("20_heuristic_trap", [
    document([[1, 2, 12, 23, 3]]),
    document([[19, 91, 11, 99]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
