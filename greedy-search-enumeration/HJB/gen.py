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
MAX_COUNT = 500000
MAX_VALUE = 1000000000
MAX_INPUT_BYTES = 5500000
MAX_OUTPUT_BYTES = 11


def direct_goodness(values):
    count = len(values)
    distinct = sorted(set(values))
    rank = {value: index + 1 for index, value in enumerate(distinct)}
    rank_count = len(distinct)
    frequency = [0] * (rank_count + 1)
    prefix = [0] * (rank_count + 1)
    answer = 0
    for start in range(2, count + 1):
        newest = start - 1
        running = values[newest - 1]
        for left_start in range(newest, 0, -1):
            running = min(running, values[left_start - 1])
            frequency[rank[running]] += 1
        total = 0
        for value_rank in range(1, rank_count + 1):
            total += frequency[value_rank]
            prefix[value_rank] = total
        running = values[start - 1]
        for right_end in range(start, count + 1):
            running = min(running, values[right_end - 1])
            answer += prefix[rank[running]]
        answer %= MOD
    return answer


def naive_goodness(values):
    count = len(values)
    answer = 0
    for left_start in range(count):
        for left_end in range(left_start, count):
            left_min = min(values[left_start:left_end + 1])
            for right_start in range(left_end + 1, count):
                right_min = values[right_start]
                for right_end in range(right_start, count):
                    right_min = min(right_min, values[right_end])
                    if left_min <= right_min:
                        answer += 1
    return answer % MOD


def all_pairs_total(count):
    total = 0
    left_segments = 0
    for start in range(2, count + 1):
        left_segments += start - 1
        total += left_segments * (count - start + 1)
    return total % MOD


def input_text(values):
    return f"{len(values)}\n" + " ".join(str(value) for value in values) + "\n"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    values = [int(token) for token in tokens[1:count + 1]]
    return f"{direct_goodness(values)}\n"


SAMPLE = [5, 3, 0, 9, 8]
assert direct_goodness(SAMPLE) == 21
assert naive_goodness(SAMPLE) == 21
assert direct_goodness([7]) == 0
assert direct_goodness([1, 1]) == 1
assert direct_goodness([2, 1]) == 0
assert direct_goodness([1, 2, 3, 4, 5]) == all_pairs_total(5) == 35
assert all_pairs_total(1) == 0

check_rng = random.Random(20261203)
for trial in range(200):
    size = check_rng.randint(1, 7)
    sample_values = [check_rng.randint(0, 3) for _ in range(size)]
    assert direct_goodness(sample_values) == naive_goodness(sample_values), sample_values


def ascending(count, step):
    return [index * step for index in range(count)]


def descending(count, step):
    return [(count - index) * step for index in range(count)]


def sawtooth(count, period):
    return [(index % period) * 1000 + index // period for index in range(count)]


def organ_pipe(count):
    half = count // 2
    return list(range(half)) + list(range(count - half, 0, -1))


def alternating(count, low, high):
    return [high if index % 2 == 0 else low for index in range(count)]


def clustered(count):
    rng = random.Random(77)
    return [rng.choice([0, 1, 2, MAX_VALUE]) for _ in range(count)]


def valley_values(count, valley):
    values = []
    for position in range(1, count + 1):
        if position <= valley:
            values.append(2 * (valley - position))
        else:
            values.append(2 * (position - valley) - 1)
    return values


def triangle(value):
    if value <= 0:
        return 0
    return value * (value + 1) // 2


def valley_total(count, valley):
    total = 0
    for end in range(valley, count + 1):
        total += valley * triangle(count - end)
    total += all_pairs_total(count - valley)
    for end in range(1, valley):
        total += end * triangle(count - 2 * valley + end)
    return total % MOD


for check_count in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12):
    for check_valley in range(1, check_count + 1):
        assert valley_total(check_count, check_valley) == direct_goodness(
            valley_values(check_count, check_valley)), (check_count, check_valley)


def permutation_values(count, rng, step):
    order = list(range(count))
    rng.shuffle(order)
    return [value * step for value in order]


suite = Suite("HJB", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample("5\n5 3 0 9 8 \n")

suite.add_many("02_tiny", [
    input_text([0]),
    input_text([MAX_VALUE]),
    input_text([0, 0]),
    input_text([MAX_VALUE, 0]),
    input_text([0, MAX_VALUE]),
    input_text([7, 7, 7]),
])

suite.add_many("03_boundary", [
    input_text([0, 0, 0]),
    input_text([MAX_VALUE, MAX_VALUE]),
    input_text([0] * 200),
    input_text([MAX_VALUE] * 200),
    input_text([0] + [MAX_VALUE] * 199),
    input_text([MAX_VALUE] * 199 + [0]),
    input_text([0, MAX_VALUE, 0, MAX_VALUE, 0]),
])

suite.add_many("04_structured", [
    input_text(ascending(350, 2000)),
    input_text(descending(350, 2000)),
    input_text([500] * 350),
    input_text(alternating(350, 0, MAX_VALUE)),
    input_text(clustered(350)),
    input_text(organ_pipe(350)),
    input_text(sawtooth(350, 9)),
    input_text(permutation_values(300, random.Random(41), 3000)),
])

max_decreasing = descending(MAX_COUNT, 2000)
suite.add("05_adversarial", "decreasing_max", input_text(max_decreasing),
          expected="0\n")
mid_valley = valley_values(200000, 60000)
suite.add("05_adversarial", "valley_mid", input_text(mid_valley),
          expected=f"{valley_total(200000, 60000)}\n")
suite.add_many("05_adversarial", [
    input_text(permutation_values(550, random.Random(51), 1800)),
    input_text(sawtooth(550, 5)),
    input_text(sawtooth(550, 2)),
    input_text(organ_pipe(550)),
])


def random_block(rng, size):
    count = rng.randint(2, size * 4)
    top = rng.choice([1, 3, 20, 1000, MAX_VALUE])
    return input_text([rng.randint(0, top) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=200)
extra_rng = random.Random(9001)
for extra in range(24):
    count = extra_rng.randint(2, 260)
    top = extra_rng.choice([0, 1, 2, 7, 5000, MAX_VALUE])
    suite.add("06_random", f"extra{extra:02d}",
              input_text([extra_rng.randint(0, top) for _ in range(count)]))


EXHAUSTIVE_ALPHABET = (3, 5, 9)


def exhaustive_blocks():
    base = len(EXHAUSTIVE_ALPHABET)
    for length in range(1, 5):
        for code in range(base ** length):
            digits = []
            current = code
            for _ in range(length):
                digits.append(EXHAUSTIVE_ALPHABET[current % base])
                current //= base
            yield f"l{length}_{code:03d}", input_text(list(reversed(digits)))


suite.exhaustive_cases(exhaustive_blocks)

max_equal = [MAX_VALUE] * MAX_COUNT
suite.add("08_max_input", "maximum_values", input_text(max_equal),
          expected=f"{all_pairs_total(MAX_COUNT)}\n")

output_equal = [MAX_VALUE] * 200000
suite.add("09_max_output", "wide_answer", input_text(output_equal),
          expected=f"{all_pairs_total(200000)}\n")

suite.add_many("10_format", [
    "5\n5 3 0 9 8  \n",
    "5\n5   3 0    9 8\n",
    "5\r\n5 3 0 9 8\r\n",
    "5\n5 3 0 9 8\n\n",
    "4\n1 2 3 4",
])

suite.add_many("11_state", [
    input_text([1, 2, 3, 4] * 60),
    input_text([4, 3, 2, 1] * 60),
    input_text([0, MAX_VALUE] * 80),
    input_text(ascending(60, 1000) + descending(60, 1000)),
])

suite.add("12_numeric", "equal_4000", input_text([MAX_VALUE] * 4000),
          expected=f"{all_pairs_total(4000)}\n")
suite.add_many("12_numeric", [
    input_text([0] * 400),
    input_text(alternating(400, 0, MAX_VALUE)),
    input_text(descending(400, 2500)),
])

long_valley = valley_values(MAX_COUNT, 123457)
suite.add("13_long_run", "periodic_valley", input_text(long_valley),
          expected=f"{valley_total(MAX_COUNT, 123457)}\n")

suite.add("14_extreme", "zero_max_length", input_text([0] * MAX_COUNT),
          expected=f"{all_pairs_total(MAX_COUNT)}\n")

suite.add_many("15_envelope", [
    "3\n007 0 0008\n",
    "4\n1\t2\t3\t4\n",
    "2\n0 1",
    "5\n5 3 0 9 8   \n",
    "5\n\n5 3 0 9 8\n\n",
])

suite.add("16_recursion", "deep_descent", input_text(descending(400000, 1)),
          expected="0\n")

suite.add("17_memory", "full_ascending", input_text(ascending(MAX_COUNT, 1)),
          expected=f"{all_pairs_total(MAX_COUNT)}\n")

suite.skip("18_precision",
           "The statement counts whole segment pairs modulo 1000000007, so "
           "no fractional or floating-point rounding can occur.")

collision_rng = random.Random(4242)
suite.add("19_collision", "clustered_values",
          input_text([collision_rng.choice([0, 1, 2, 3, 5, 8]) for _ in range(1500)]))
suite.add("19_collision", "bucket_edges",
          input_text([value % 5 for value in range(1300)]))

suite.add_many("20_heuristic_trap", [
    input_text([5, 1, 4, 0, 3, 2]),
    input_text([1, 100, 2, 3, 0, 50]),
    input_text([2, 2, 1, 1, 3, 3]),
    input_text([9, 0, 8, 1, 7, 2, 6, 3]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
