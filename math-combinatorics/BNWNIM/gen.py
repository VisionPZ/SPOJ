#!/usr/bin/env python3
import itertools
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_ROWS = 50
MAX_BEADS = 100
MAX_CASES = 100
XOR_STATES = 128


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        row_count = tokens[cursor]
        cursor += 1
        black_counts = tokens[cursor:cursor + row_count]
        cursor += row_count
        white_counts = tokens[cursor:cursor + row_count]
        cursor += row_count
        cases.append((black_counts, white_counts))
    return cases


def fold_grundy(gaps):
    value = 0
    for gap in reversed(gaps):
        if gap < value:
            value = gap
        else:
            value = gap + 1
    return value


def row_distribution(black_count, white_count):
    if black_count == 0:
        return {white_count: 1}
    if white_count == 0:
        return {black_count % 2: 1}
    max_grundy = white_count + 1
    stride = max_grundy + 1
    counts = [[0] * stride for _ in range(white_count + 1)]
    for spare in range(white_count + 1):
        counts[spare][spare] = 1
    for _ in range(black_count):
        prefix = [[0] * stride for _ in range(white_count + 1)]
        suffix = [[0] * stride for _ in range(white_count + 1)]
        for spare in range(white_count + 1):
            running = 0
            for grundy in range(stride):
                running += counts[spare][grundy]
                prefix[spare][grundy] = running
            running = 0
            for grundy in range(stride - 1, -1, -1):
                running += counts[spare][grundy]
                suffix[spare][grundy] = running
        next_counts = [[0] * stride for _ in range(white_count + 1)]
        for total in range(white_count + 1):
            for result in range(stride):
                if result < max_grundy and result <= total:
                    next_counts[total][result] += suffix[total - result][result + 1]
                if result > 0:
                    gap = result - 1
                    if gap <= total:
                        next_counts[total][result] += prefix[total - gap][result - 1]
        counts = next_counts
    total_ways = sum(counts[white_count])
    return {grundy: Fraction(count, total_ways)
            for grundy, count in enumerate(counts[white_count]) if count}


def combine(distributions):
    combined = {0: Fraction(1)}
    for distribution in distributions:
        next_combined = {}
        for state, state_probability in combined.items():
            for grundy, grundy_probability in distribution.items():
                key = state ^ grundy
                next_combined[key] = next_combined.get(key, Fraction(0)) + state_probability * grundy_probability
        combined = next_combined
    return Fraction(1) - combined.get(0, Fraction(0))


def oracle(text):
    answers = []
    for black_counts, white_counts in parse(text):
        distributions = [row_distribution(black, white)
                         for black, white in zip(black_counts, white_counts)]
        win = combine(distributions)
        scaled = (win.numerator * 1000000 * 2 + win.denominator) // (2 * win.denominator)
        answers.append(f"{scaled // 1000000}.{scaled % 1000000:06d}")
    return "\n".join(answers) + "\n"


SAMPLE = """4
1
0
2
1
2
0
1
2
2
2
2 5
2 0
"""
SAMPLE_OUT = """1.000000
0.000000
0.666667
0.666667
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1\n0\n2\n") == "1.000000\n"
assert oracle("1\n1\n2\n0\n") == "0.000000\n"
assert oracle("1\n2\n0 0\n2 2\n") == "0.000000\n"
assert row_distribution(1, 2) == {0: Fraction(1, 3), 2: Fraction(1, 3), 3: Fraction(1, 3)}
assert row_distribution(2, 0) == {0: Fraction(1)}


def case_text(cases):
    parts = [str(len(cases))]
    for black_counts, white_counts in cases:
        parts.append(str(len(black_counts)))
        parts.append(" ".join(str(value) for value in black_counts))
        parts.append(" ".join(str(value) for value in white_counts))
    return "\n".join(parts) + "\n"


def random_case(rng, row_count, max_beads):
    blacks = [rng.randint(0, max_beads) for _ in range(row_count)]
    whites = [rng.randint(0, max_beads) for _ in range(row_count)]
    return (blacks, whites)


suite = Suite("BNWNIM", oracle, ROOT, level=2,
              max_input_bytes=33000, max_output_bytes=900)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([([0], [0])]),
    case_text([([1], [0])]),
    case_text([([0], [1])]),
    case_text([([1], [1])]),
    case_text([([0], [2]), ([2], [0])]),
    case_text([([1, 1], [1, 1])]),
    case_text([([0, 0], [1, 2])]),
    case_text([([3], [3])]),
    case_text([([7], [0])]),
    case_text([([0], [7])]),
])

suite.add_many("03_boundary", [
    case_text([([0], [MAX_BEADS])]),
    case_text([([MAX_BEADS], [0])]),
    case_text([([MAX_BEADS], [MAX_BEADS])]),
    case_text([([0] * MAX_ROWS, [MAX_BEADS] * MAX_ROWS)]),
    case_text([([MAX_BEADS] * MAX_ROWS, [0] * MAX_ROWS)]),
    case_text([([0, MAX_BEADS], [MAX_BEADS, 0])]),
])

suite.add_many("04_structured", [
    case_text([([0] * 10, [5] * 10)]),
    case_text([([5] * 10, [0] * 10)]),
    case_text([([1] * 10, [1] * 10)]),
    case_text([([2, 2, 2, 2], [3, 3, 3, 3])]),
    case_text([([0, 1, 2, 3], [3, 2, 1, 0])]),
    case_text([([10, 0, 10, 0], [0, 10, 0, 10])]),
])

suite.add_many("05_adversarial", [
    case_text([([1], [1]), ([1], [1]), ([1], [1]), ([1], [1])]),
    case_text([([2], [2]), ([2], [2]), ([2], [2])]),
    case_text([([0], [0]), ([0], [0]), ([0], [0]), ([0], [0])]),
    case_text([([100], [100])]),
    case_text([([0] * 50, [100] * 50)]),
    case_text([([50] * 50, [50] * 50)]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(20):
        cases.append(random_case(rng, rng.randint(1, 10), 8))
    return case_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    index = 0
    for black_count in range(0, 5):
        for white_count in range(0, 5):
            if black_count + white_count > 7:
                continue
            yield f"e{black_count}_{white_count}", case_text([([black_count], [white_count])])
            index += 1
    for black_count in (1, 2, 3):
        for white_count in (1, 2, 3):
            yield (f"p{black_count}_{white_count}",
                   case_text([([black_count], [white_count]), ([white_count], [black_count])]))


suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "hundred_max", case_text(
    [([0] * MAX_ROWS, [MAX_BEADS] * MAX_ROWS) for _ in range(MAX_CASES)]
))
suite.add("09_max_output", "hundred_lines", case_text(
    [([index % (MAX_ROWS + 1)], [MAX_BEADS - index % (MAX_ROWS + 1)])
     for index in range(MAX_CASES)]
))
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    " 4\n 1\n  0\n 2\n 1\n 2\n 0\n 1\n 2\n 2\n 2\n 2  5\n 2 0\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("11_state", [
    case_text([([1], [2])] * 20),
    case_text([([1], [2]), ([2], [0]), ([0], [3]), ([3], [3])] * 5),
])
suite.add_many("12_numeric", [
    case_text([([MAX_BEADS] * 2, [MAX_BEADS] * 2)]),
    case_text([([0] * 2, [MAX_BEADS] * 2)]),
    case_text([([MAX_BEADS - 1, MAX_BEADS], [MAX_BEADS, MAX_BEADS - 1])]),
])
suite.add("13_long_run", "hundred_max_again", case_text(
    [([50] * MAX_ROWS, [0] * MAX_ROWS) for _ in range(MAX_CASES)]
))
suite.add("14_extreme", "small_rows_many", case_text(
    [random_case(random.Random(800 + index), 10, 20) for index in range(MAX_CASES)]
))

suite.add_many("15_envelope", [
    "1\n1\n0\n1",
    "1\r\n1\r\n1\r\n1\r\n",
    "01\n01\n0\n01\n",
    "\n\n1\n\n1\n\n1\n\n1\n\n",
])
suite.add("15_envelope", "tabs", "2\n2\n0\t1\n2\t0\n2\n1\t1\n1\t1\n", raw=True)

suite.add("17_memory", "max_rows", case_text(
    [([0, 100] * (MAX_ROWS // 2), [100, 0] * (MAX_ROWS // 2)) for _ in range(MAX_CASES)]
))

suite.skip("16_recursion", "The game value comes from iterative gap dynamic programming; the statement has no recursive input shape.")
suite.skip("18_precision", "The exact answer is a rational probability rounded once; the right side is built from integer gap counts.")
suite.skip("19_collision", "The statement supplies bead counts and no attacker-chosen hash family, so there is no hash collision case.")
suite.skip("20_heuristic_trap", "The game value is an exact XOR of row Grundy scores; the statement contains no heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
