#!/usr/bin/env python3
import heapq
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

MAX_TEST_CASES = 10
MAX_WINDOW = 100000
MAX_TARGET = 100000000
MAX_VALUE = 100000000
NAIVE_WINDOW_LIMIT = 60
SAMPLE = """2
7 4
0 4 3 2
8 5
4 7 2 3 0
"""
SAMPLE_OUTPUT = "4\n5\n"


def naive_answer(target, window, values):
    sequence = list(values)
    seen = {}
    index = len(sequence)
    while index < target:
        state = tuple(sequence[-window:])
        if state in seen:
            start = seen[state]
            period = index - start
            return sequence[start + (target - 1 - start) % period]
        seen[state] = index
        present = set(state)
        candidate = 0
        while candidate in present:
            candidate += 1
        sequence.append(candidate)
        index += 1
        if len(seen) > 4 * window + 20:
            raise RuntimeError("no repeated window found")
    return sequence[target - 1]


def fast_answer(target, window, values):
    frequency = [0] * (window + 2)
    for value in values:
        if value <= window:
            frequency[value] += 1
    absent = list(range(window + 2))
    heapq.heapify(absent)
    sequence = list(values)
    for _ in range(window + 1):
        while frequency[absent[0]] > 0:
            heapq.heappop(absent)
        generated = absent[0]
        sequence.append(generated)
        expired = sequence[len(sequence) - 1 - window]
        if expired <= window:
            frequency[expired] -= 1
            if frequency[expired] == 0:
                heapq.heappush(absent, expired)
        frequency[generated] = 1
    period_start = window
    present = bytearray(window + 1)
    for value in sequence[period_start:period_start + window + 1]:
        if value > window or present[value]:
            raise RuntimeError("period block is not a permutation of 0..K")
        present[value] = 1
    target_index = target - 1
    if target_index < period_start:
        return sequence[target_index]
    within_period = (target_index - period_start) % (window + 1)
    return sequence[period_start + within_period]


def answer_case(target, window, values):
    if window <= NAIVE_WINDOW_LIMIT:
        return naive_answer(target, window, values)
    return fast_answer(target, window, values)


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    position = 1
    answers = []
    for _ in range(case_count):
        target = tokens[position]
        window = tokens[position + 1]
        position += 2
        values = tokens[position:position + window]
        position += window
        answers.append(answer_case(target, window, values))
    return "".join(str(answer) + "\n" for answer in answers)


def case_text(cases):
    lines = [str(len(cases))]
    for target, window, values in cases:
        lines.append(f"{target} {window}")
        lines.append(" ".join(str(value) for value in values))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT
assert oracle("1\n7 4\n0 4 3 2\n") == "4\n"
assert oracle("1\n100000000 3\n0 1 2\n") == "3\n"
assert oracle("1\n5 1\n0\n") == "0\n"
assert oracle("1\n6 1\n0\n") == "1\n"
assert oracle("1\n100001 100000\n" + " ".join(map(str, range(100000))) + "\n") == "100000\n"

crossing = random.Random(20261203)
for _ in range(400):
    cross_window = crossing.randint(1, 24)
    cross_values = [crossing.randrange(0, cross_window + 4) for _ in range(cross_window)]
    cross_target = crossing.randint(cross_window + 1, 900)
    assert naive_answer(cross_target, cross_window, cross_values) == fast_answer(
        cross_target, cross_window, cross_values)


def random_small_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        window = rng.randint(1, 12)
        values = [rng.randrange(0, window + 4) for _ in range(window)]
        target = rng.choice([window + 1, window + 2, rng.randint(window + 1, MAX_TARGET)])
        cases.append((target, window, values))
    return case_text(cases)


def random_wide_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        window = rng.randint(13, 400)
        values = [rng.randrange(0, window + 4) for _ in range(window)]
        target = rng.randint(window + 1, MAX_TARGET)
        cases.append((target, window, values))
    return case_text(cases)


def pairs_values(index, window=MAX_WINDOW):
    return [position // 2 for position in range(window)]


def run_block_values(index, window=MAX_WINDOW):
    return [position // 10 for position in range(window)]


def permuted_values(index, window=MAX_WINDOW):
    order = list(range(window))
    random.Random(9000 + index).shuffle(order)
    return order


def small_range_values(index, window=MAX_WINDOW):
    rng = random.Random(7000 + index)
    return [rng.randrange(0, window + 2) for _ in range(window)]


def wide_value_values(index, window=MAX_WINDOW):
    rng = random.Random(5000 + index)
    return [rng.randrange(10000000, MAX_VALUE + 1) for _ in range(window)]


def repeated_value_values(index, window=MAX_WINDOW):
    return [MAX_VALUE] * window


def alternating_values(index, window=MAX_WINDOW):
    return [MAX_VALUE if position % 2 else 0 for position in range(window)]


def clustered_values(index, window=MAX_WINDOW):
    rng = random.Random(3000 + index)
    return [rng.randrange(0, window // 10 + 2) for _ in range(window)]


def dense_cases(values_factory, case_count, target, window=MAX_WINDOW):
    return [(target, window, values_factory(index, window)) for index in range(case_count)]


def exhaustive_blocks():
    for window in (1, 2, 3):
        windows = list(itertools.product(range(window + 2), repeat=window))
        for start in range(0, len(windows), 5):
            cases = []
            for values in windows[start:start + 5]:
                cases.append((window + 1, window, list(values)))
                cases.append((3 * window + 3, window, list(values)))
            yield f"k{window}_{start:03d}", case_text(cases)


max_input_case = case_text(dense_cases(wide_value_values, MAX_TEST_CASES, MAX_TARGET))
max_output_case = case_text([
    (MAX_WINDOW + 1, MAX_WINDOW, list(range(MAX_WINDOW))),
] * MAX_TEST_CASES)

suite = Suite("AKVOD05", oracle, ROOT, level=2,
              max_input_bytes=10000000, max_output_bytes=70)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text([(2, 1, [0]), (2, 1, [1]), (2, 1, [MAX_VALUE])]),
    case_text([(3, 2, [0, 1]), (3, 2, [1, 1]), (3, 2, [0, 0])]),
    case_text([(4, 3, [0, 1, 2]), (4, 3, [2, 2, 2]), (10, 1, [0])]),
    case_text([(5, 4, [0, 0, 0, 0]), (6, 5, [4, 4, 4, 4, 4])]),
])
suite.add_many("03_boundary", [
    case_text([(MAX_TARGET, 1, [0]), (MAX_TARGET, 1, [MAX_VALUE])]),
    case_text([(2, 1, [0]), (3, 1, [MAX_VALUE]), (MAX_TEST_CASES, 1, [1])]),
    case_text([(MAX_TARGET, MAX_WINDOW, repeated_value_values(0))]),
    case_text([(MAX_TARGET, MAX_WINDOW, list(range(MAX_WINDOW)))]),
    case_text([(MAX_WINDOW + 1, MAX_WINDOW, [0] * MAX_WINDOW)]),
    case_text([(MAX_TARGET, MAX_WINDOW // 2, repeated_value_values(0, MAX_WINDOW // 2))]),
    case_text([(MAX_TARGET, MAX_WINDOW // 2, alternating_values(0, MAX_WINDOW // 2))]),
    case_text([(MAX_TARGET - 1, MAX_WINDOW, clustered_values(1))]),
])
suite.add_many("04_structured", [
    case_text([
        (MAX_TARGET, 30000, list(range(30000))),
        (MAX_TARGET, 30000, list(range(29999, -1, -1))),
        (MAX_TARGET, 30000, [0] * 30000),
        (MAX_TARGET, 30000, repeated_value_values(0, 30000)),
    ]),
    case_text(dense_cases(pairs_values, 4, MAX_TARGET, 40000)),
    case_text(dense_cases(permuted_values, 4, MAX_TARGET, 40000)),
    case_text(dense_cases(run_block_values, 3, MAX_TARGET, 40000)),
    case_text(dense_cases(small_range_values, 3, MAX_TARGET, 40000)),
])
suite.add_many("05_adversarial", [
    case_text(dense_cases(pairs_values, 6, MAX_TARGET)),
    case_text(dense_cases(small_range_values, 6, MAX_TARGET)),
    case_text(dense_cases(permuted_values, 2, MAX_TARGET)),
])
suite.random_cases(random_small_block, seeds=32, per_seed=20)
for wide_seed in range(16):
    wide_rng = random.Random(20260000 + wide_seed * 7919 + 13)
    suite.add("06_random", f"wide{wide_seed:02d}",
              random_wide_block(wide_rng, MAX_TEST_CASES), seed=32 + wide_seed)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "wide", max_input_case)
suite.add("09_max_output", "six_digit", max_output_case)
sample_crlf = SAMPLE.replace("\n", "\r\n")
suite.add_many("10_format", [
    sample_crlf,
    "2\n\n\n7   4\n  0 4 3 2  \n\n8 5\n4 7 2 3 0\n\n",
    "3\n7\t4\n0\t4\t3\t2\n8 5\n4 7 2 3 0\n  6 3\n  0 1 2  \n",
    "1\n   8 5   \n 4 7 2 3 0 \n",
])
suite.add_many("11_state", [
    case_text([(position + 30001, 30000, pairs_values(0, 30000))
               for position in range(MAX_TEST_CASES)]),
    case_text([(MAX_TARGET, 20000, pairs_values(0, 20000)),
               (MAX_TARGET, 20000, repeated_value_values(0, 20000)),
               (MAX_TARGET, 20000, pairs_values(0, 20000)),
               (MAX_TARGET, 20000, list(range(20000))),
               (MAX_TARGET, 20000, pairs_values(0, 20000)),
               (MAX_TARGET, 20000, alternating_values(0, 20000)),
               (MAX_TARGET, 20000, pairs_values(0, 20000)),
               (MAX_TARGET, 20000, clustered_values(3, 20000)),
               (MAX_TARGET, 20000, pairs_values(0, 20000)),
               (MAX_TARGET, 20000, small_range_values(0, 20000))]),
    case_text([(MAX_TARGET, 40, [position % 7 for position in range(40)])] * MAX_TEST_CASES),
])
suite.add_many("12_numeric", [
    case_text([
        (MAX_TARGET, MAX_WINDOW, repeated_value_values(0)),
        (MAX_TARGET, MAX_WINDOW, [0] * MAX_WINDOW),
        (MAX_TARGET, MAX_WINDOW, list(range(MAX_WINDOW - 1, -1, -1))),
        (MAX_TARGET, 30000, [position % 1000 for position in range(30000)]),
        (MAX_TARGET, 1, [MAX_VALUE]),
        (MAX_TARGET, MAX_WINDOW, alternating_values(0)),
        (MAX_TARGET, MAX_WINDOW - 1, alternating_values(0, MAX_WINDOW - 1)),
        (MAX_TARGET, 40000, clustered_values(4, 40000)),
        (MAX_TARGET, 2, [MAX_VALUE, 0]),
    ]),
    case_text([
        (MAX_WINDOW + 1, MAX_WINDOW, list(range(MAX_WINDOW))),
        (MAX_TARGET, MAX_WINDOW, [MAX_VALUE - position for position in range(MAX_WINDOW)]),
        (MAX_TARGET, MAX_WINDOW, [0, MAX_VALUE] * (MAX_WINDOW // 2)),
    ]),
])
suite.add("13_long_run", "max_repeat",
          case_text([(MAX_TARGET, MAX_WINDOW,
                      [position % 1000 for position in range(MAX_WINDOW)])
                     for _ in range(MAX_TEST_CASES)]))
suite.add("14_extreme", "combined",
          case_text([(MAX_TARGET, MAX_WINDOW, repeated_value_values(index))
                     for index in range(MAX_TEST_CASES)]))
suite.add("15_envelope", "no_trailing_newline",
          "3\n7 4\n0 4 3 2\n8 5\n4 7 2 3 0\n6 3\n5 5 5", raw=True)
suite.add_many("15_envelope", [
    "2\r\n9 4\r\n0 4 3 2\r\n6 3\r\n5 5 5\r\n",
    "2\n10\t3\n0\t4\t3\n7 2\n9 1\n",
    "1\n" + "0" * 40 + "7 " + "0" * 40 + "4\n" + " ".join(
        ["0" * 30 + digit for digit in ("0", "4", "3", "2")]) + "\n",
    "\n\n\n2\n\n7 4\n\n0 4 3 2\n\n8 5\n\n4 7 2 3 0\n\n\n",
])
suite.skip("16_recursion",
           "the statement defines an iterative rule with no recursive structure to deepen")
suite.skip("17_memory",
           "the largest legal allocation is the O(K) counter table already covered by 14_extreme")
suite.skip("18_precision",
           "every value is an exact integer mex, so the statement has no rounding boundary")
suite.skip("19_collision",
           "the program indexes integer counters directly and uses no hash container")
suite.add("20_heuristic_trap", "pairs_rescan",
          case_text([(MAX_TARGET - 7 * index, MAX_WINDOW, pairs_values(0))
                     for index in range(MAX_TEST_CASES)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
