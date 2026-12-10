#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    for candidate in (ancestor / "skills" / "spoj" / "tools", ancestor / "bin"):
        if (candidate / "spoj_hardcases.py").exists():
            sys.path.insert(0, str(candidate))
            break
    else:
        continue
    break
from spoj_hardcases import Suite

TIME_LIMIT = 10 ** 9
WORD_LIMIT = 100000
MAX_INPUT_BYTES = 1_000_018
MAX_OUTPUT_BYTES = 7


def make_case(word_count, delay, times):
    if len(times) != word_count:
        raise ValueError("timestamp count does not match the declared word count")
    if not 1 <= word_count <= WORD_LIMIT:
        raise ValueError("word count outside the statement bounds")
    if not 1 <= delay <= TIME_LIMIT:
        raise ValueError("delay outside the statement bounds")
    if times and (times[0] < 1 or times[-1] > TIME_LIMIT):
        raise ValueError("timestamp outside the statement bounds")
    for index in range(1, len(times)):
        if times[index] <= times[index - 1]:
            raise ValueError("timestamps must increase strictly")
    return f"{word_count} {delay}\n" + " ".join(str(value) for value in times) + "\n"


def oracle(text):
    tokens = text.split()
    answers = []
    position = 0
    while position + 1 < len(tokens):
        word_count = int(tokens[position])
        delay = int(tokens[position + 1])
        position += 2
        if word_count <= 0 or position + word_count > len(tokens):
            break
        times = [int(value) for value in tokens[position:position + word_count]]
        position += word_count
        suffix_length = 1
        boundary = word_count - 1
        while boundary > 0 and times[boundary] - times[boundary - 1] <= delay:
            suffix_length += 1
            boundary -= 1
        answers.append(str(suffix_length))
    return "\n".join(answers) + "\n"


def brute_oracle(text):
    tokens = text.split()
    answers = []
    position = 0
    while position + 1 < len(tokens):
        word_count = int(tokens[position])
        delay = int(tokens[position + 1])
        position += 2
        if word_count <= 0 or position + word_count > len(tokens):
            break
        screen = []
        for offset in range(word_count):
            moment = int(tokens[position + offset])
            if screen and moment - screen[-1] > delay:
                screen.clear()
            screen.append(moment)
        position += word_count
        answers.append(str(len(screen)))
    return "\n".join(answers) + "\n"


def times_from_gaps(gaps):
    times = [1]
    for gap in gaps:
        times.append(times[-1] + gap)
    return times


def blocked_times(block_length, block_count, inner_gap, outer_gap):
    times = []
    current = 1
    for _ in range(block_count):
        for step in range(block_length):
            times.append(current + step * inner_gap)
        current = times[-1] + outer_gap
    return times


SAMPLE_ONE = make_case(6, 5, [1, 3, 8, 14, 19, 20])
SAMPLE_TWO = make_case(6, 1, [1, 3, 5, 7, 9, 10])
assert oracle(SAMPLE_ONE) == "3\n"
assert oracle(SAMPLE_TWO) == "2\n"
assert oracle(SAMPLE_ONE + SAMPLE_TWO) == "3\n2\n"
assert oracle("1 1000000000\n1000000000\n") == "1\n"
assert oracle("3 1\n1 2 4\n0 0\n") == "1\n"
assert oracle("2 1 1 3 2 1 4 5 0 0\n") == "1\n2\n"
for delay_value in range(1, 5):
    for size_value in range(1, 5):
        for timestamp_set in itertools.combinations(range(1, 7), size_value):
            one_case = make_case(size_value, delay_value, list(timestamp_set))
            assert oracle(one_case) == brute_oracle(one_case)
for cross_seed in range(24):
    cross_rng = random.Random(991730 + cross_seed)
    for _ in range(8):
        cross_size = cross_rng.randint(1, 40)
        cross_times = sorted(cross_rng.sample(range(1, 400), cross_size))
        cross_delay = cross_rng.randint(1, 20)
        one_case = make_case(cross_size, cross_delay, cross_times)
        assert oracle(one_case) == brute_oracle(one_case)


def random_block(rng, per_seed):
    word_count = rng.randint(2, 900)
    delay = rng.choice([1, 2, 3, 5, 7, 10, 999999999, TIME_LIMIT,
                        rng.randint(1, TIME_LIMIT)])
    if rng.random() < 0.5:
        times = sorted(rng.sample(range(1, 30001), word_count))
    else:
        times = sorted(rng.sample(range(1, TIME_LIMIT + 1), word_count))
    block = make_case(word_count, delay, times)
    if rng.random() < 0.35:
        extra_count = rng.randint(2, 60)
        extra_delay = rng.choice([1, 7, TIME_LIMIT])
        extra_times = sorted(rng.sample(range(1, 5001), extra_count))
        block += make_case(extra_count, extra_delay, extra_times)
    return block


def exhaustive_cases():
    index = 0
    for delay in range(1, 5):
        for size in range(1, 5):
            for timestamps in itertools.combinations(range(2, 7), size):
                yield f"d{delay}n{size}v{index:03d}", make_case(size, delay, list(timestamps))
                index += 1


suite = Suite("RETO1", oracle, ROOT, level=2, max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_ONE)
suite.add_many("02_tiny", [
    make_case(1, 1, [1]),
    make_case(1, 1, [1000000000]),
    make_case(1, 1000000000, [1]),
    make_case(1, 1000000000, [1000000000]),
    make_case(2, 1000000000, [1, 2]),
    make_case(2, 1000000000, [1, 1000000000]),
    make_case(3, 1, [1, 2, 3]),
    make_case(4, 1, [1, 2, 3, 4]),
    make_case(3, 1000000000, [1, 2, 3]),
    SAMPLE_TWO,
])
suite.add_many("03_boundary", [
    make_case(2, 2, [1, 3]),
    make_case(2, 2, [1, 4]),
    make_case(2, 999999999, [1, 1000000000]),
    make_case(3, 1000000000, [1, 500000000, 1000000000]),
    make_case(1, 2, [1000000000]),
    make_case(3, 1, [1, 2, 4]),
    make_case(4, 5, [1, 3, 8, 13]),
    make_case(4, 5, [1, 3, 8, 14]),
    make_case(2, 1, [999999999, 1000000000]),
    make_case(3, 3, [7, 10, 13]),
])
suite.add_many("04_structured", [
    make_case(1000, 1000000000, list(range(1, 1001))),
    make_case(1000, 1, list(range(1, 2001, 2))),
    make_case(1000, 1, [1 + 2 * index for index in range(1, 1001)]),
    make_case(1000, 5, [1 + 5 * index for index in range(1000)]),
    make_case(1000, 5, [1 + 6 * index for index in range(1000)]),
    make_case(1000, 5, times_from_gaps([1 + (index % 9) for index in range(999)])),
    make_case(1000, 5, times_from_gaps([9 - (index % 9) for index in range(999)])),
    make_case(1200, 100, blocked_times(100, 12, 1, 1000)),
])
suite.add_many("05_adversarial", [
    SAMPLE_ONE + SAMPLE_TWO,
    make_case(100000, 1, [1 + 2 * index for index in range(100000)]),
    make_case(5, 5, [1, 2, 3, 4, 100]),
    make_case(5, 5, [1, 100, 101, 102, 103]),
    make_case(1000, 2, [1 + 2 * index for index in range(1000)]),
    make_case(1000, 2, [1 + 3 * index for index in range(1000)]),
    make_case(100000, 5, [1 + 100 * index for index in range(100000)]),
    make_case(2000, 7, times_from_gaps([7 if index % 3 else 8 for index in range(1999)])),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "dense_tail", make_case(100000, 1000000000,
                                                 [999900000 + index for index in range(100000)]))
suite.add("09_max_output", "dense_tail", make_case(100000, 999999999,
                                                   [999900000 + index for index in range(100000)]))
suite.add_many("10_format", [
    "6 5\r\n1 3 8 14 19 20\r\n",
    "  6   5  \n\n 1 3 8 14 19 20 \n",
    "6\n5\n1\n3\n8\n14\n19\n20\n",
    "\t6\t5\t\n\t1\t3\t8\t14\t19\t20\t\n",
    "6 5\n1 3 8 14 19 20\n\n\n",
])
suite.add_many("11_state", [
    make_case(800, 5, blocked_times(4, 200, 1, 1000)),
    make_case(600, 2, blocked_times(3, 200, 2, 1000)),
    make_case(5, 5, [1, 2, 3, 100, 200]),
    make_case(5, 5, [1, 2, 3, 4, 5]),
    make_case(1000, 1, [1 + 1000 * index for index in range(1000)]),
    make_case(2000, 5, blocked_times(2, 1000, 1, 200)),
    SAMPLE_TWO + SAMPLE_ONE + make_case(3, 3, [4, 6, 9]),
])
suite.add_many("12_numeric", [
    make_case(100000, 1000000000, [900000000 + 1000 * index for index in range(100000)]),
    make_case(2, 1, [1, 1000000000]),
    make_case(100000, 1, list(range(1, 100001))),
    make_case(3, 1000000000, [999999998, 999999999, 1000000000]),
    make_case(2, 1000000000, [999999998, 999999999]),
    make_case(4, 1000000000, [1, 333333334, 666666667, 1000000000]),
])
suite.add_many("13_long_run", [
    make_case(100000, 1, times_from_gaps([1 if index % 2 == 0 else 2 for index in range(99999)])),
    make_case(99999, 5, blocked_times(3, 33333, 1, 50)),
])
suite.add_many("14_extreme", [
    make_case(100000, 1000000000, [1 + 9999 * index for index in range(100000)]),
    make_case(100000, 1000000000, [1] + [1 + 999999999 * index // 99999 for index in range(1, 100000)]),
])
suite.add_many("15_envelope", [
    "5 2\n1 3 5 8 11",
    "6 5\r\n1 3 8 14 19 20\r\n6 1\r\n1 3 5 7 9 10\r\n",
    "0006 0005\n0001 0003 0008 0014 0019 0020\n",
    "\n\n  6 5 \n\n 1 3 8 14 19 20 \n\n",
    "6 5\n1 3 8 14 19 20\n0 0\n",
    "\t\t6\t5\n1\t3\t8\t14\t19\t20\n",
])
suite.skip("16_recursion", "the statement has no recursive structure; the scan is a single linear pass over timestamps")
suite.add("17_memory", "dense_block", make_case(100000, 1,
                                                [500000000 + index for index in range(100000)]))
suite.skip("18_precision", "every quantity is an integer timestamp subtraction, so no floating point rounding exists")
suite.skip("19_collision", "the task never hashes or orders keys; only consecutive timestamp gaps are compared")
suite.add_many("20_heuristic_trap", [
    make_case(6, 5, [1, 2, 3, 100, 101, 102]),
    make_case(5, 3, [1, 2, 10, 11, 12]),
    make_case(7, 4, [1, 2, 3, 4, 20, 21, 22]),
    make_case(6, 10, [1, 11, 21, 31, 41, 1000]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
