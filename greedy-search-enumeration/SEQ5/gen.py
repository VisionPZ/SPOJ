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

MAX_COUNT = 1 << 20
MAX_VALUE = (1 << 32) - 1


def case_text(values, lower, upper):
    return f"{len(values)} {lower} {upper}\n" + "".join(f"{value}\n" for value in values)


def distinct_text(count, start):
    return f"{count} 1 {count}\n" + "".join(f"{start + index}\n" for index in range(count))


def brute(values, lower, upper):
    total = 0
    for left in range(len(values)):
        distinct = set()
        for right in range(left, len(values)):
            distinct.add(values[right])
            if lower <= len(distinct) <= upper:
                total += 1
    return total


def count_by_lengths(count, lower, upper):
    def prefix(limit):
        if limit <= 0:
            return 0
        if limit >= count:
            return count * (count + 1) // 2
        return limit * count - limit * (limit - 1) // 2
    return prefix(upper) - prefix(lower - 1)


def count_at_most_divide(values, limit):
    count = len(values)
    if limit <= 0:
        return 0
    if limit >= len(set(values)):
        return count * (count + 1) // 2

    def count_range(low, high):
        if high - low <= 1:
            return 1
        middle = (low + high) // 2
        total = count_range(low, middle) + count_range(middle, high)
        frequency = {}
        distinct = 0
        for position in range(low, middle):
            value = values[position]
            seen = frequency.get(value, 0)
            if seen == 0:
                distinct += 1
            frequency[value] = seen + 1
        right = middle
        for left in range(low, middle):
            while right < high:
                value = values[right]
                seen = frequency.get(value, 0)
                if seen == 0:
                    distinct += 1
                frequency[value] = seen + 1
                if distinct > limit:
                    frequency[value] = seen
                    if seen == 0:
                        distinct -= 1
                    break
                right += 1
            total += right - middle
            value = values[left]
            remaining = frequency[value] - 1
            if remaining == 0:
                del frequency[value]
                distinct -= 1
            else:
                frequency[value] = remaining
        return total

    return count_range(0, count)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lower = int(tokens[1])
    upper = int(tokens[2])
    values = [int(token) for token in tokens[3:3 + count]]
    distinct_total = len(set(values))
    if distinct_total == count:
        return f"{count_by_lengths(count, lower, upper)}\n"
    return f"{count_at_most_divide(values, upper) - count_at_most_divide(values, lower - 1)}\n"


SAMPLE = """4 1 2
231
19
7
19
"""
SAMPLE_OUT = """8
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle(case_text([MAX_VALUE], 1, 1)) == "1\n"
assert oracle(case_text([1, 1, 1], 1, 3)) == "6\n"
assert oracle(case_text([1, 1, 1], 2, 2)) == "0\n"
assert oracle(case_text([1, 2, 3], 1, 3)) == "6\n"
assert oracle(case_text([1, 2, 1], 2, 2)) == "3\n"
assert oracle(case_text([0, 0, 1, 0, 2], 2, 2)) == "6\n"
assert oracle(case_text([0, MAX_VALUE, 0, 1], 2, 3)) == "6\n"

rng_check = random.Random(20261203)
for _ in range(400):
    length = rng_check.randint(1, 12)
    values = [rng_check.randint(1, 5) for _ in range(length)]
    lower = rng_check.randint(1, length)
    upper = rng_check.randint(lower, length)
    expected = str(brute(values, lower, upper)) + "\n"
    assert oracle(case_text(values, lower, upper)) == expected
    assert count_at_most_divide(values, upper) == sum(
        1
        for left in range(length)
        for right in range(left, length)
        if len(set(values[left:right + 1])) <= upper
    )

suite = Suite("SEQ5", oracle, ROOT, level=2,
              max_input_bytes=11600000, max_output_bytes=13)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text([1], 1, 1),
    case_text([MAX_VALUE], 1, 1),
    case_text([1, 1], 1, 1),
    case_text([1, 1], 1, 2),
    case_text([1, 2], 2, 2),
    case_text([1, 1, 1], 1, 3),
    case_text([1, 2, 3], 1, 3),
    case_text([1, 2, 3], 3, 3),
    case_text([MAX_VALUE, 1], 1, 2),
    case_text([5, 5, 5, 5], 1, 1),
])
ascending = list(range(1, 201))
descending = list(range(200, 0, -1))
suite.add_many("03_boundary", [
    case_text([0], 1, 1),
    case_text([0, 0, 1, 0, 2], 2, 2),
    case_text([0, MAX_VALUE, 0, 1, MAX_VALUE, 0], 2, 3),
    case_text([2], 1, 1),
    case_text([1, MAX_VALUE], 1, 1),
    case_text([1, MAX_VALUE], 1, 2),
    case_text([1, MAX_VALUE], 2, 2),
    case_text([MAX_VALUE, MAX_VALUE, MAX_VALUE], 1, 3),
    case_text([1, 2, MAX_VALUE], 2, 3),
    case_text(list(range(3000000000, 3000000000 + 4096)), 1, 4096),
    case_text(list(range(3000000000, 3000000000 + 4096)), 4096, 4096),
    case_text(list(range(3000000000, 3000000000 + 4096)), 1, 1),
    case_text([MAX_VALUE] * 4096, 1, 1),
    case_text([MAX_VALUE] * 4096, 2, 4096),
])
suite.add_many("04_structured", [
    case_text(ascending, 1, 200),
    case_text(descending, 50, 100),
    case_text([7] * 200, 1, 1),
    case_text([1, 2] * 100, 1, 1),
    case_text([1, 2] * 100, 2, 2),
    case_text([1] * 50 + [2] * 50 + [3] * 50 + [4] * 50, 2, 3),
    case_text([1, 2, 3, 2, 1] * 40, 2, 4),
    case_text([1, 1, 2, 1, 3, 1, 4, 1] * 25, 1, 2),
    case_text([9, 8, 7, 6, 5, 4, 3, 2, 1] * 22, 3, 6),
])

distinct_block = "".join(
    f"{3000000000 + index}\n" for index in range(MAX_COUNT)
)
suite.add(
    "05_adversarial",
    "distinct_center",
    f"{MAX_COUNT} {MAX_COUNT // 2} {MAX_COUNT // 2}\n" + distinct_block,
)
suite.add_many("05_adversarial", [
    case_text([1, 2] * (MAX_COUNT // 8), 1, 1),
    case_text([index % 64 + 1 for index in range(MAX_COUNT // 4)], 1, 1),
    case_text([1] * (MAX_COUNT // 4), 2, 2),
])


def random_block(rng, per_seed):
    length = rng.randint(60, 600)
    mode = rng.randint(0, 3)
    if mode == 0:
        values = [rng.randint(1, 5) for _ in range(length)]
    elif mode == 1:
        values = [rng.randint(1, 50) for _ in range(length)]
    elif mode == 2:
        values = [rng.randint(1, MAX_VALUE) for _ in range(length)]
    else:
        values = [rng.randint(1, MAX_VALUE) if rng.random() < 0.3 else rng.randint(1, 8)
                  for _ in range(length)]
    lower = rng.randint(1, length)
    upper = rng.randint(lower, length)
    return case_text(values, lower, upper)


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_cases():
    for length in range(1, 5):
        for digits in itertools.product((6, 7), repeat=length):
            values = list(digits)
            for lower in range(1, length + 1):
                for upper in range(lower, length + 1):
                    label = f"n{length}_{''.join(map(str, digits))}_{lower}{upper}"
                    yield label, case_text(values, lower, upper)


suite.exhaustive_cases(exhaustive_cases)
suite.add(
    "08_max_input",
    "distinct",
    f"{MAX_COUNT} {MAX_COUNT // 2} {MAX_COUNT}\n" + distinct_block,
)
suite.add(
    "09_max_output",
    "all_valid",
    f"{MAX_COUNT} 1 {MAX_COUNT}\n" + "1\n" * MAX_COUNT,
)
suite.add_many("10_format", [
    "4 1 2\r\n231\r\n19\r\n7\r\n19\r\n",
    "  4   1  2  \n 231 \n19\n7\n19\n",
    "4\t1\t2\n231\n19\n7\n19\n",
    "4 1 2\n\n231\n19\n7\n19\n",
    "3 1 2\n5\n7\n5",
])
suite.add_many("11_state", [
    case_text(list(range(1, 1001)), 1, 3),
    case_text(list(range(2000, 1000, -1)), 5, 7),
    case_text([index % 17 + 1 for index in range(5000)], 2, 4),
])
suite.add_many("12_numeric", [
    case_text([MAX_VALUE] * 1000, 1, 1),
    case_text([MAX_VALUE - index for index in range(5000)], 1, 2),
    case_text([1] * 999 + [MAX_VALUE], 1, 1000),
])
suite.add(
    "13_long_run",
    "alternating",
    f"{MAX_COUNT} 1 2\n" + "1\n2\n" * (MAX_COUNT // 2),
)
extreme_block = "".join(
    f"{4294967295 - index}\n" for index in range(MAX_COUNT)
)
suite.add(
    "14_extreme",
    "two_passes",
    f"{MAX_COUNT} {MAX_COUNT // 4} {3 * MAX_COUNT // 4}\n" + extreme_block,
)
suite.add("15_envelope", "no_newline", "4 1 2\n231\n19\n7\n19", raw=True)
suite.add("15_envelope", "tabs", "3\t1\t2\n5\t7\t5\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n4 1 2\n\n231\n\n19\n7\n19\n\n", raw=True)
suite.add("17_memory", "max_table", f"{MAX_COUNT} 1 {MAX_COUNT}\n" + distinct_block)
suite.skip("16_recursion", "The sliding window is an explicit two-pointer loop; the statement has no recursive structure.")
suite.skip("18_precision", "Every count and answer is an integer; the statement has no floating-point values.")
suite.skip("19_collision", "The statement supplies plain integer values and no adversary-chosen hash family, so the fixed table is not attackable within the input contract.")
suite.skip("20_heuristic_trap", "The two-pointer window counts every block exactly; there is no heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
