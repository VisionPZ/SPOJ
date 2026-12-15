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

MOD = 10**9
SAMPLE = "2\n1\n3\n"


def brute(values):
    count = len(values)
    total = 0
    for start in range(count):
        lowest = 10**18
        highest = -1
        for end in range(start, count):
            value = values[end]
            if value < lowest:
                lowest = value
            if value > highest:
                highest = value
            total += lowest * highest * (end - start + 1)
    return total % MOD


def fast(values):
    count = len(values)
    if count == 0:
        return 0
    lowest = min(values)
    highest = max(values)
    if lowest == highest:
        value = lowest % MOD
        return value * value % MOD * (count * (count + 1) * (count + 2) // 6) % MOD
    total = 0
    pending = [(0, count - 1)]
    while pending:
        left, right = pending.pop()
        if left == right:
            total = (total + values[left] * values[left]) % MOD
            continue
        middle = (left + right) >> 1
        width = right - middle
        min_right = [0] * (width + 1)
        max_right = [0] * (width + 1)
        running_min = values[middle + 1]
        running_max = running_min
        for step in range(1, width + 1):
            value = values[middle + step]
            if value < running_min:
                running_min = value
            if value > running_max:
                running_max = value
            min_right[step] = running_min
            max_right[step] = running_max
        pref_min = [0] * (width + 1)
        pref_min_j = [0] * (width + 1)
        pref_max = [0] * (width + 1)
        pref_max_j = [0] * (width + 1)
        pref_mm = [0] * (width + 1)
        pref_mm_j = [0] * (width + 1)
        sum_min = sum_min_j = sum_max = sum_max_j = sum_mm = sum_mm_j = 0
        for step in range(1, width + 1):
            position = middle + step
            low = min_right[step]
            high = max_right[step]
            product = low * high
            sum_min += low
            sum_min_j += low * position
            sum_max += high
            sum_max_j += high * position
            sum_mm += product
            sum_mm_j += product * position
            pref_min[step] = sum_min
            pref_min_j[step] = sum_min_j
            pref_max[step] = sum_max
            pref_max_j[step] = sum_max_j
            pref_mm[step] = sum_mm
            pref_mm_j[step] = sum_mm_j
        low_pointer = 0
        high_pointer = 0
        left_min = values[middle]
        left_max = values[middle]
        for start in range(middle, left - 1, -1):
            value = values[start]
            if value < left_min:
                left_min = value
            if value > left_max:
                left_max = value
            while low_pointer < width and min_right[low_pointer + 1] >= left_min:
                low_pointer += 1
            while high_pointer < width and max_right[high_pointer + 1] <= left_max:
                high_pointer += 1
            base = middle - start + 1
            if low_pointer <= high_pointer:
                if low_pointer >= 1:
                    length = low_pointer
                    span = length * base + (1 + length) * length // 2
                    total = (total + left_min * left_max * span) % MOD
                if high_pointer >= low_pointer + 1:
                    total = (total + left_max * (
                        (pref_min_j[high_pointer] - pref_min_j[low_pointer])
                        - (start - 1) * (pref_min[high_pointer] - pref_min[low_pointer]))) % MOD
                if width >= high_pointer + 1:
                    total = (total + (
                        (pref_mm_j[width] - pref_mm_j[high_pointer])
                        - (start - 1) * (pref_mm[width] - pref_mm[high_pointer]))) % MOD
            else:
                if high_pointer >= 1:
                    length = high_pointer
                    span = length * base + (1 + length) * length // 2
                    total = (total + left_min * left_max * span) % MOD
                if low_pointer >= high_pointer + 1:
                    total = (total + left_min * (
                        (pref_max_j[low_pointer] - pref_max_j[high_pointer])
                        - (start - 1) * (pref_max[low_pointer] - pref_max[high_pointer]))) % MOD
                if width >= low_pointer + 1:
                    total = (total + (
                        (pref_mm_j[width] - pref_mm_j[low_pointer])
                        - (start - 1) * (pref_mm[width] - pref_mm[low_pointer]))) % MOD
        pending.append((left, middle))
        pending.append((middle + 1, right))
    return total % MOD


for trial in range(2000):
    generator = random.Random(7700 + trial)
    size = generator.randint(1, 9)
    sample = [generator.randint(1, 8) for _ in range(size)]
    assert fast(sample) == brute(sample), sample


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:1 + count]]
    return f"{fast(values)}\n"


assert oracle(SAMPLE) == "16\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(map(str, values)) + "\n"


def nine_digit_case():
    generator = random.Random(424242)
    while True:
        values = [generator.randint(1, 10**8) for _ in range(generator.randint(2, 12))]
        if fast(values) >= 100000000:
            return values


NINE = nine_digit_case()
MAX_VALUES = [10**8] * 500000
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(NINE)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NORMA2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([4]),
    document([10**8]),
    document([4, 4]),
    document([4, 2]),
    document([2, 4]),
    document([3, 1, 2]),
])
suite.add_many("03_boundary", [
    document([1, 10**8]),
    document([10**8, 1]),
    document([10**8, 1, 10**8]),
    document([2, 2, 3]),
    document([10**8, 10**8]),
    document([10**8, 10**8 - 1, 10**8]),
    document([2, 10**8]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 100),
    document([1, 10**8] * 50),
    document([5, 5, 4, 4, 3, 3, 2, 2, 1, 1]),
])
suite.add_many("05_adversarial", [
    document(list(range(1, 51)) + list(range(49, 0, -1))),
    document(list(range(49, 0, -1)) + list(range(2, 51))),
    document([10**8 if index % 2 == 0 else 1 for index in range(200)]),
    document([index % 10 + 1 for index in range(1000)]),
    document(list(range(1, 1001)) + list(range(999, 0, -1))),
])


def random_block(generator, count):
    size = generator.randint(1, count)
    values = []
    for _ in range(size):
        if generator.random() < 0.5:
            values.append(generator.randint(1, 10))
        else:
            values.append(generator.randint(1, 10**8))
    return document(values)


suite.random_cases(random_block, seeds=32, per_seed=60)


def exhaustive_blocks():
    cases = []
    for length in (1, 2):
        for values in itertools.product([1, 2, 3], repeat=length):
            cases.append(list(values))
    for values in itertools.product([1, 2], repeat=3):
        cases.append(list(values))
    for index, values in enumerate(cases):
        if values == [1, 3]:
            continue
        yield f"g{index:03d}", document(values)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n",
    "2\r\n1\r\n2\r\n",
    "2\n1\t2\n",
    "\n2\n1\n2\n",
    "1\n5   \n",
])
suite.add_many("11_state", [
    document([1, 2, 3]),
    document([3, 2, 1]),
    "2\n5 5\n",
    document([10**8, 1, 10**8, 1]),
    document([1, 10**8, 1, 10**8]),
])
suite.add_many("12_numeric", [
    document([10**8] * 1000),
    document([10**8, 1] * 500),
    document([10**8 - 1, 10**8] * 100),
    document([1] * 1000),
])
suite.add("13_long_run", "all_ones", document([1] * 500000))
suite.add("14_extreme", "alternating_extremes", document([10**8, 1] * 250000))
suite.add("15_envelope", "no_final_newline", "1\n42", raw=True)
suite.add("15_envelope", "tabs_and_blank", "2\n\t1\t\n2\t\n")
suite.skip("16_recursion", "iterative divide and conquer over an explicit stack, depth is bounded by log2 N")
suite.skip("17_memory", "the maximum allocation is the fixed 500005 element tables, exercised by the maximum input case")
suite.skip("18_precision", "every value is an integer reduced modulo 10^9, so there is no rounding boundary to probe")
suite.skip("19_collision", "no hashing or keyed container is used, only monotonic pointers and prefix sums")
suite.add("20_heuristic_trap", "equal_thresholds", document([3, 1, 3, 1, 3, 1, 3]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
