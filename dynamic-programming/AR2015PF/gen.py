#!/usr/bin/env python3
import functools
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

MAX_PADS = 1000
MAX_DISTANCE = 1000000000


def parse(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        pad_count = tokens[cursor]
        jump_distance = tokens[cursor + 1]
        cursor += 2
        positions = tokens[cursor:cursor + pad_count + 2]
        cursor += pad_count + 2
        ropes = tokens[cursor:cursor + pad_count + 1]
        cursor += pad_count + 1
        cases.append((pad_count, jump_distance, positions, ropes))
    return cases


def brute_case(pad_count, jump_distance, positions, ropes):
    gaps = tuple(positions[index + 1] - positions[index] for index in range(pad_count + 1))

    @functools.lru_cache(maxsize=None)
    def solve(step_index, state):
        if step_index == pad_count + 1:
            return 0
        current_gaps = list(state)
        current_slacks = [ropes[index] - current_gaps[index] for index in range(pad_count + 1)]
        needed_pull = current_gaps[step_index] - jump_distance
        if needed_pull <= 0:
            return solve(step_index + 1, tuple(current_gaps))
        best = 1 + solve(step_index + 1, tuple(current_gaps))
        if step_index < pad_count:
            available = sum(current_slacks[step_index + 1:])
            if needed_pull <= available:
                next_gaps = current_gaps[:]
                next_gaps[step_index] -= needed_pull
                remaining = needed_pull
                for rope_index in range(step_index + 1, pad_count + 1):
                    used = min(remaining, current_slacks[rope_index])
                    next_gaps[rope_index] += used
                    remaining -= used
                    if remaining == 0:
                        break
                best = min(best, solve(step_index + 1, tuple(next_gaps)))
        return best

    return solve(0, gaps)


def simple_case(pad_count, jump_distance, positions, ropes):
    gaps = [positions[index + 1] - positions[index] for index in range(pad_count + 1)]
    if all(gap <= jump_distance for gap in gaps):
        return 0
    if all(rope == gap for gap, rope in zip(gaps, ropes)):
        return sum(1 for gap in gaps if gap > jump_distance)
    raise ValueError("large case needs a brute-force oracle")


def oracle(text):
    answers = []
    for case_index, (pad_count, jump_distance, positions, ropes) in enumerate(parse(text), 1):
        if pad_count <= 11:
            answer = brute_case(pad_count, jump_distance, positions, ropes)
        else:
            answer = simple_case(pad_count, jump_distance, positions, ropes)
        answers.append(f"Case {case_index}: {answer}")
    return "\n".join(answers) + "\n"


SAMPLE = ("5\n1 10\n0 10 20\n10 10\n\n1 10\n0 11 20\n11 10\n\n"
          "1 10\n0 11 20\n11 9\n\n1 5\n0 10 20\n20 20\n\n1 5\n0 10 20\n20 12\n")
SAMPLE_OUT = "Case 1: 0\nCase 2: 0\nCase 3: 1\nCase 4: 1\nCase 5: 2\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 100\n0 50 100\n100 100\n") == "Case 1: 0\n"
assert oracle("1\n1 100\n0 50 100\n100 50\n") == "Case 1: 0\n"
assert oracle("1\n1 50\n0 50 100\n50 50\n") == "Case 1: 0\n"
assert brute_case(4, 3, [0, 1, 3, 8, 11, 14], [6, 3, 8, 4, 4]) == 1


def case_text(cases):
    pieces = [str(len(cases))]
    for pad_count, jump_distance, positions, ropes in cases:
        pieces.append(f"{pad_count} {jump_distance}")
        pieces.append(" ".join(str(value) for value in positions))
        pieces.append(" ".join(str(value) for value in ropes))
    return "\n".join(pieces) + "\n"


def one(pad_count, jump_distance, positions, ropes):
    return case_text([(pad_count, jump_distance, positions, ropes)])


def make_case(rng, pad_count, max_gap, extra_slack):
    positions = [0]
    for _ in range(pad_count + 1):
        positions.append(positions[-1] + rng.randint(1, max_gap))
    ropes = [positions[index + 1] - positions[index] + rng.randint(0, extra_slack)
             for index in range(pad_count + 1)]
    return (pad_count, rng.randint(1, max_gap * 2), positions, ropes)


suite = Suite("AR2015PF", oracle, ROOT, level=2,
              max_input_bytes=1050000, max_output_bytes=750)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    one(1, 10, [0, 10, 20], [10, 10]),
    one(1, 10, [0, 11, 20], [11, 9]),
    one(1, 1, [0, 1, 2], [1, 1]),
    one(1, 1, [0, 2, 4], [2, 2]),
    one(1, 1, [0, 3, 4], [4, 1]),
    one(2, 1, [0, 1, 2, 3], [1, 1, 1]),
    one(2, 2, [0, 3, 4, 8], [5, 5, 5]),
    one(2, 3, [0, 5, 10, 15], [15, 15, 15]),
    one(3, 1, [0, 2, 4, 6, 8], [2, 2, 2, 2]),
    one(3, 4, [0, 5, 10, 15, 20], [20, 20, 20, 20]),
])

suite.add_many("03_boundary", [
    one(1, 1, [0, 1, 1000000000], [1, 1000000000]),
    one(1, 1000000000, [0, 1, 1000000000], [1, 1000000000]),
    one(1, 1000000000, [0, 1000000000, 1000000000], [1000000000, 1000000000]),
    one(2, 1, [0, 1000000000, 1000000000, 1000000000], [1000000000] * 3),
    one(2, 1000000000, [0, 1, 2, 3], [3, 3, 3]),
    one(4, 1, [0, 2, 4, 6, 8, 10], [10] * 5),
    one(4, 100, [0, 100, 200, 300, 400, 500], [500] * 5),
    one(6, 2, [0, 3, 6, 9, 12, 15, 18, 21], [18] * 7),
])

suite.add_many("04_structured", [
    one(6, 3, [0, 4, 8, 12, 16, 20, 24, 28], [4, 4, 4, 4, 4, 4, 8]),
    one(6, 3, [0, 4, 8, 12, 16, 20, 24, 28], [8, 8, 8, 8, 8, 8, 8]),
    one(6, 3, [0, 2, 4, 6, 8, 10, 12, 14], [2, 2, 2, 2, 2, 2, 2]),
    one(6, 10, [0, 4, 8, 12, 16, 20, 24, 28], [24] * 7),
    one(6, 5, [0, 6, 12, 18, 24, 30, 36, 42], [36] * 7),
    one(6, 5, [0, 7, 14, 21, 28, 35, 42, 49], [14, 14, 14, 14, 14, 14, 14]),
    one(6, 1, [0, 10, 20, 30, 40, 50, 60, 70], [60] * 7),
    one(6, 9, [0, 10, 20, 30, 40, 50, 60, 70], [50] * 7),
])

suite.add_many("05_adversarial", [
    one(4, 3, [0, 1, 3, 8, 11, 14], [6, 3, 8, 4, 4]),
    one(8, 2, list(range(0, 19, 2)), [2, 2, 2, 2, 2, 2, 2, 2, 2]),
    one(8, 2, list(range(0, 19, 2)), [4] * 9),
    one(8, 5, list(range(0, 19, 2)), [19] * 9),
    one(10, 1, list(range(0, 24, 2)), [30] * 11),
    one(10, 3, list(range(0, 24, 2)), [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]),
    one(11, 2, [0, 3, 7, 12, 18, 25, 33, 42, 52, 63, 75, 88, 102], [110] * 12),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        pad_count = rng.randint(1, 8)
        max_gap = rng.choice([2, 3, 5, 10])
        cases.append(make_case(rng, pad_count, max_gap, rng.choice([0, 1, 3, 8])))
    return case_text(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for jump_distance in (2, 3):
        for gaps in itertools.product((2, 4), repeat=2):
            positions = [0]
            for gap in gaps:
                positions.append(positions[-1] + gap)
            for slack_values in itertools.product((0, 3), repeat=2):
                ropes = [gap + slack for gap, slack in zip(gaps, slack_values)]
                label = f"n1_d{jump_distance}_{''.join(map(str, gaps))}_{''.join(map(str, slack_values))}"
                yield label, one(1, jump_distance, positions, ropes)
    for gaps in itertools.product((2, 4), repeat=3):
        positions = [0]
        for gap in gaps:
            positions.append(positions[-1] + gap)
        for slack_values in itertools.product((0, 3), repeat=3):
            ropes = [gap + slack for gap, slack in zip(gaps, slack_values)]
            label = f"n2_d3_{''.join(map(str, gaps))}_{''.join(map(str, slack_values))}"
            yield label, one(2, 3, positions, ropes)


suite.exhaustive_cases(exhaustive_cases)


def wide_case(seed, count, mode):
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        positions = [0]
        for _ in range(MAX_PADS + 1):
            positions.append(positions[-1] + rng.randint(1, 1000000))
        if mode == 0:
            jump_distance = 1000000000
            ropes = [1000000000] * (MAX_PADS + 1)
        else:
            jump_distance = 1
            ropes = [positions[index + 1] - positions[index] for index in range(MAX_PADS + 1)]
        cases.append((MAX_PADS, jump_distance, positions, ropes))
    return cases


suite.add("08_max_input", "fifty_small_jumps", case_text(wide_case(801, 50, 0)))
suite.add("09_max_output", "fifty_long_answers", case_text(wide_case(802, 50, 1)))
suite.add_many("10_format", [
    SAMPLE.replace("\n\n", "\n"),
    SAMPLE.replace("\n", "\r\n"),
    " 1\t1 10\n 0\t10 20\n 10  10 \n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("11_state", [
    SAMPLE * 10,
    (SAMPLE * 5) + "5\n1 10\n0 11 20\n11 9\n\n1 10\n0 11 20\n11 10\n\n1 5\n0 10 20\n20 20\n\n1 5\n0 10 20\n20 12\n\n1 10\n0 10 20\n10 10\n",
    "1\n1 10\n0 10 20\n10 10\n" * 20,
])
suite.add_many("12_numeric", [
    one(4, 1000000000, [0, 1000000000, 1000000000, 1000000000, 1000000000, 1000000000], [1000000000] * 5),
    one(5, 1, [0, 1000000000, 1000000000, 1000000000, 1000000000, 1000000000, 1000000000], [1000000000] * 6),
    one(6, 999999999, [0, 1000000000, 1000000000, 1000000000, 1000000000, 1000000000, 1000000000, 1000000000], [1000000000] * 7),
])
suite.add("13_long_run", "fifty_full_runs", case_text(wide_case(803, 50, 1)))
suite.add("14_extreme", "combined_max", case_text(wide_case(804, 50, 1)))

suite.add_many("15_envelope", [
    "1\n1 10\n0 11 20\n11 10",
    "1\r\n1\r\n10\r\n0 10 20\r\n10 10\r\n",
    "01\n01 010\n000 010 020\n010 010\n",
    "\n\n1\n\n1 10\n\n0 10 20\n\n10 10\n\n",
])
suite.add("15_envelope", "tabs", "1\t1\t10\t0\t10\t20\t10\t10\n", raw=True)

suite.add("17_memory", "full_table", case_text(wide_case(805, 50, 0)))
suite.add("20_heuristic_trap", "pull_too_far", one(4, 1, [0, 3, 9, 12, 15, 16], [3, 11, 6, 3, 5]))

suite.skip("16_recursion", "The frontier dynamic program is iterative; the statement has no recursive structure.")
suite.skip("18_precision", "Every gap, rope and answer is a nonnegative integer; the statement has no floating point.")
suite.skip("19_collision", "The statement has fixed integer gaps and ropes and no attacker-chosen hash keys.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
