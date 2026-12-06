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


def make_case(word_count, delay, times):
    return f"{word_count} {delay}\n" + " ".join(str(value) for value in times) + "\n"


def times_from_gaps(gaps):
    times = [1]
    for gap in gaps:
        times.append(times[-1] + gap)
    return times


def oracle(text):
    tokens = text.split()
    answers = []
    position = 0
    while position < len(tokens):
        word_count = int(tokens[position])
        delay = int(tokens[position + 1])
        position += 2
        if word_count <= 0:
            break
        times = [int(value) for value in tokens[position:position + word_count]]
        position += word_count
        suffix = 1
        for index in range(word_count - 1, 0, -1):
            if times[index] - times[index - 1] > delay:
                break
            suffix += 1
        answers.append(str(suffix))
    return "\n".join(answers) + "\n"


SAMPLE_ONE = make_case(6, 5, [1, 3, 8, 14, 19, 20])
SAMPLE_TWO = make_case(6, 1, [1, 3, 5, 7, 9, 10])
assert oracle(SAMPLE_ONE) == "3\n"
assert oracle(SAMPLE_TWO) == "2\n"
assert oracle("1 1000000000\n1000000000\n") == "1\n"
assert oracle("3 1\n1 2 4\n") == "1\n"
assert oracle(SAMPLE_ONE + SAMPLE_TWO) == "3\n2\n"


def random_case(rng, count):
    word_count = rng.randint(50, 500)
    delay = rng.choice([1, 2, 3, 7, 1000000000, rng.randint(1, 1000000000)])
    if rng.random() < 0.5:
        times = sorted(rng.sample(range(1, 5001), word_count))
    else:
        times = sorted(rng.sample(range(1, 1000000001), word_count))
    return make_case(word_count, delay, times)


def exhaustive_cases():
    index = 0
    for delay in range(4, 7):
        for word_count in range(1, 5):
            for times in itertools.combinations(range(1, 6), word_count):
                yield f"e{index:03d}", make_case(word_count, delay, list(times))
                index += 1


def repeated_block_case(block_length, block_count, inner_gap, outer_gap, delay):
    times = []
    current = 1
    for _ in range(block_count):
        for step in range(block_length):
            times.append(current + step * inner_gap)
        current += outer_gap
    return make_case(len(times), delay, times)


spread_times = [900000000 + 999 * index for index in range(100000)]
suite = Suite("RETO1", oracle, ROOT)
suite.sample(SAMPLE_ONE)
suite.add_many("02_tiny", [
    make_case(1, 1, [1]),
    make_case(1, 1, [1000000000]),
    make_case(1, 1000000000, [1]),
    make_case(1, 1000000000, [1000000000]),
    make_case(2, 1000000000, [1, 2]),
    make_case(2, 1000000000, [1, 1000000000]),
    SAMPLE_TWO,
])
suite.add_many("03_boundary", [
    make_case(2, 1, [1, 2]),
    make_case(2, 1, [1, 3]),
    make_case(2, 2, [1, 3]),
    make_case(2, 2, [1, 4]),
    make_case(3, 1, [1, 2, 3]),
    make_case(3, 1, [1, 2, 4]),
    make_case(4, 5, [1, 3, 8, 9]),
    make_case(2, 1000000000, [999999999, 1000000000]),
    make_case(3, 1000000000, [1, 500000000, 1000000000]),
    make_case(1, 2, [1000000000]),
])
suite.add_many("04_structured", [
    make_case(1000, 1000000000, list(range(1, 1001))),
    make_case(1000, 1, list(range(1, 1001))),
    make_case(1000, 1, [1 + 2 * index for index in range(1000)]),
    make_case(1000, 50, [1 + 100 * (index // 2) + (index % 2) for index in range(1000)]),
    make_case(1200, 100, [1 + 1000 * (index // 100) + (index % 100) for index in range(1200)]),
    make_case(1000, 5, times_from_gaps([1 + (index % 10) for index in range(999)])),
    make_case(1000, 5, times_from_gaps([10 - (index % 10) for index in range(999)])),
])
suite.add_many("05_adversarial", [
    SAMPLE_ONE + SAMPLE_TWO,
    make_case(100000, 1, [1 + 2 * index for index in range(100000)]),
    make_case(5, 5, [1, 2, 3, 4, 100]),
    make_case(5, 5, [1, 100, 101, 102, 103]),
    make_case(1000, 2, [1 + 2 * index for index in range(1000)]),
    make_case(1000, 2, [1 + 3 * index for index in range(1000)]),
    make_case(100000, 5, [1 + 100 * index for index in range(100000)]),
])
suite.random_cases(random_case, seeds=16, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "spread", make_case(100000, 1000000000, spread_times))
suite.add("09_max_output", "spread", make_case(100000, 999999999, spread_times))
suite.add_many("10_format", [
    "6 5\r\n1 3 8 14 19 20\r\n",
    "  6   5  \n\n 1 3 8 14 19 20 \n",
    "6\n5\n1\n3\n8\n14\n19\n20\n",
    "\t6\t5\t\n\t1\t3\t8\t14\t19\t20\t\n",
    "6 5\n1 3 8 14 19 20\n\n\n",
])
suite.add_many("11_state", [
    repeated_block_case(4, 200, 1, 1000, 5),
    repeated_block_case(3, 200, 2, 1000, 2),
    make_case(5, 5, [1, 2, 3, 100, 200]),
    make_case(5, 5, [1, 2, 3, 4, 5]),
    make_case(1000, 1, [1 + 1000 * index for index in range(1000)]),
    repeated_block_case(2, 1000, 1, 200, 5),
])
suite.add_many("12_numeric", [
    make_case(100000, 1000000000, [900000000 + 1000 * index for index in range(100000)]),
    make_case(2, 1, [1, 1000000000]),
    make_case(100000, 1, list(range(1, 100001))),
    make_case(3, 1000000000, [999999998, 999999999, 1000000000]),
    make_case(2, 999999999, [1, 1000000000]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
