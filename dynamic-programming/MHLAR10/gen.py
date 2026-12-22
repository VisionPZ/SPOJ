#!/usr/bin/env python3
import itertools
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "MHLAR10"
MOD = 100000000
MAX_M = 10 ** 9
MAX_N = 100
SAMPLE = """8 7
0 3
2 5
5 8
1 3
3 6
4 6
0 2
1 1
0 1
2 1
0 1
0 0
"""


def parse_cases(text):
    tokens = text.split()
    cases = []
    at = 0
    while at + 1 < len(tokens):
        day_length = int(tokens[at])
        activity_count = int(tokens[at + 1])
        at += 2
        if day_length == 0 and activity_count == 0:
            break
        intervals = []
        for _ in range(activity_count):
            start = int(tokens[at])
            finish = int(tokens[at + 1])
            at += 2
            intervals.append((start, finish))
        cases.append((day_length, intervals))
    return cases


def covers(intervals, day_length):
    reach = 0
    for left, right in sorted(intervals):
        if left > reach:
            return False
        if right > reach:
            reach = right
        if reach >= day_length:
            return True
    return reach >= day_length


def brute(day_length, intervals):
    count = len(intervals)
    total = 0
    for mask in range(1, 1 << count):
        chosen = [intervals[index] for index in range(count) if (mask >> index) & 1]
        if not covers(chosen, day_length):
            continue
        minimal = True
        for skip in range(len(chosen)):
            if covers(chosen[:skip] + chosen[skip + 1:], day_length):
                minimal = False
                break
        if minimal:
            total += 1
    return total % MOD


def memo_count(day_length, intervals):
    ordered = sorted(intervals)
    count = len(ordered)
    left = [item[0] for item in ordered]
    right = [item[1] for item in ordered]

    @lru_cache(maxsize=None)
    def extend(previous, current):
        total = 1 if right[current] == day_length else 0
        for next_index in range(current + 1, count):
            if left[next_index] <= left[current] or right[next_index] <= right[current]:
                continue
            if left[next_index] > right[current]:
                continue
            if previous >= 0 and right[previous] >= left[next_index]:
                continue
            total += extend(current, next_index)
        return total % MOD

    answer = 0
    for first in range(count):
        if left[first] != 0:
            continue
        if right[first] == day_length:
            answer += 1
        for second in range(first + 1, count):
            if left[second] <= left[first] or right[second] <= right[first]:
                continue
            if left[second] > right[first]:
                continue
            answer += extend(first, second)
    return answer % MOD


def oracle(text):
    answers = []
    for day_length, intervals in parse_cases(text):
        if len(intervals) <= 12:
            answers.append(str(brute(day_length, intervals)))
        else:
            answers.append(str(memo_count(day_length, intervals)))
    return "\n".join(answers) + "\n"


def case_text(cases):
    lines = []
    for day_length, intervals in cases:
        lines.append(f"{day_length} {len(intervals)}")
        for start, finish in intervals:
            lines.append(f"{start} {finish}")
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def single_case(day_length, intervals):
    return case_text([(day_length, intervals)])


def random_case(rng, max_n, max_m):
    day_length = rng.randint(1, max_m)
    activity_count = rng.randint(1, max_n)
    intervals = []
    for _ in range(activity_count):
        start = rng.randint(0, day_length - 1)
        finish = rng.randint(start + 1, day_length)
        intervals.append((start, finish))
    return day_length, intervals


def random_block(rng, per_seed):
    cases = []
    for _ in range(max(1, per_seed // 20)):
        if rng.random() < 0.5:
            cases.append(random_case(rng, 20, 30))
        else:
            cases.append(random_case(rng, 20, MAX_M))
    return case_text(cases)


def chain_case(day_length, count, step):
    intervals = []
    for index in range(count):
        start = min(day_length - 1, index * step)
        finish = min(day_length, start + 2 * step)
        if finish <= start:
            finish = start + 1
        intervals.append((start, finish))
    return day_length, intervals


def dense_case():
    day_length = 1000
    anchors = [(0, 100)] + [(index * 100 - 50, index * 100 + 100)
                           for index in range(1, 10)]
    intervals = anchors * 9
    return day_length, intervals


def sparse_overlap_case():
    intervals = [(2 * index, 2 * index + 3) for index in range(MAX_N)]
    return 201, intervals


def exhaustive_inputs():
    cases = []
    for day_length in range(1, 5):
        legal = [(start, finish) for start in range(day_length)
                 for finish in range(start + 1, day_length + 1)]
        for size in range(1, 4):
            for combo in itertools.combinations_with_replacement(legal, size):
                cases.append((day_length, list(combo)))
    return [("small_multiset_space", case_text(cases))]


def build_max_input():
    rng = random.Random(90210)
    cases = [chain_case(MAX_M, MAX_N, MAX_M // (MAX_N - 1)) for _ in range(3)]
    text = case_text(cases)
    while len(text) < 95000:
        cases.append(random_case(rng, 6, 40))
        text = case_text(cases)
    return text


def build_max_output():
    rng = random.Random(31415)
    cases = []
    output_length = 0
    while output_length < 9500:
        day_length, intervals = random_case(rng, 3, 50)
        cases.append((day_length, intervals))
        output_length += len(oracle(single_case(day_length, intervals)))
    return case_text(cases)


def greedy_cover(day_length, intervals):
    reach = 0
    chosen = []
    while reach < day_length:
        best = None
        for left, right in intervals:
            if left <= reach and right > reach:
                if best is None or right > best[1]:
                    best = (left, right)
        if best is None:
            return None
        chosen.append(best)
        reach = best[1]
    return chosen


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=100000, max_output_bytes=10000)

    assert oracle(SAMPLE) == "4\n1\n0\n"
    check_rng = random.Random(777)
    for _ in range(150):
        day_length, intervals = random_case(check_rng, 9, 12)
        assert brute(day_length, intervals) == memo_count(day_length, intervals), (
            day_length, intervals)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        single_case(1, [(0, 1)]),
        single_case(2, [(0, 1)]),
        single_case(5, [(0, 5)]),
        single_case(5, [(0, 2), (2, 5)]),
        single_case(1, [(0, 1), (0, 1)]),
    ])

    suite.add_many("03_boundary", [
        single_case(MAX_M, [(0, MAX_M)]),
        single_case(MAX_M, [(0, MAX_M - 1), (MAX_M - 1, MAX_M)]),
        single_case(MAX_M, [(0, 1), (0, MAX_M), (MAX_M - 1, MAX_M)]),
        single_case(1, [(0, 1), (0, 1), (0, 1)]),
        single_case(MAX_M, [(MAX_M - 1, MAX_M)]),
    ])

    suite.add_many("04_structured", [
        case_text([(index + 1, [(step, step + 1) for step in range(index + 1)])
                   for index in range(4)]),
        case_text([(index + 1, [(step, step + 1) for step in range(index, -1, -1)])
                   for index in range(4)]),
        single_case(9, [(0, 9)] * 7),
        single_case(9, [(0, 4), (0, 4), (4, 9), (4, 9)]),
        single_case(10, [(index, index + 5) for index in range(0, 6)]),
        single_case(10, [(0, 2), (7, 10), (2, 7), (1, 9), (0, 10)]),
    ])

    suite.add_many("05_adversarial", [
        case_text([dense_case()]),
        case_text([sparse_overlap_case()]),
        single_case(1000, [(0, 500)] * 50 + [(500, 1000)] * 50),
        single_case(MAX_M, [(index, MAX_M - MAX_N + index) for index in range(MAX_N)]
                    + [(MAX_M - 1, MAX_M)]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "many_cases", build_max_input())
    suite.add("09_max_output", "long_output", build_max_output())

    suite.add_many("10_format", [
        "  3   2 \n 0  1 \n 1  3 \n 0  0 \n",
        "\n\n3 2\n\n0 1\n\n1 3\n\n0 0\n\n",
        "3\r\n2\r\n0 1\r\n1 3\r\n0 0\r\n",
        "0003 0002\n000 0001\n0001 0003\n0000 0000\n",
        "3\t2\n0\t1\n1\t3\n0\t0\n",
    ])

    repeated = single_case(4, [(0, 2), (1, 4), (2, 4)])
    alternating = single_case(6, [(0, 3), (3, 6)])
    suite.add_many("11_state", [
        repeated * 100,
        (alternating + repeated) * 50,
        repeated * 50 + alternating * 50,
    ])

    suite.add_many("12_numeric", [
        single_case(MAX_M, [(0, MAX_M - 1), (MAX_M - 1, MAX_M), (0, MAX_M)]),
        single_case(MAX_M, [(0, MAX_M)] * MAX_N),
        case_text([dense_case(), dense_case()]),
        single_case(MAX_M, [(0, 500000000), (499999999, MAX_M)]),
    ])

    suite.add("13_long_run", "dense_repeated",
              case_text([dense_case() for _ in range(12)] +
                        [sparse_overlap_case() for _ in range(12)]))

    extreme_cases = [chain_case(MAX_M, MAX_N, MAX_M // (MAX_N - 1)) for _ in range(20)]
    extreme_cases.append(dense_case())
    extreme_cases.append((MAX_M, [(0, MAX_M)] * MAX_N))
    suite.add("14_extreme", "combined_maxima", case_text(extreme_cases))

    suite.add_many("15_envelope", [
        ("no_trailing_newline", "3 2\n0 1\n1 3\n0 0", True),
        ("tabs", "5\t3\n0\t2\n2\t4\n4\t5\n0\t0\n", True),
        ("carriage_returns", "3 2\r\n0 1\r\n1 3\r\n0 0\r\n", True),
        ("leading_zeros", "0000000003 0002\n000 0001\n0001 0003\n0 0\n", True),
        ("trailing_spaces", "3 2 \n0 1 \n1 3 \n0 0 \n", True),
        ("huge_token", "0" * 100 + "3 2\n0 1\n1 3\n0 0\n", True),
        ("blank_separators", "\n3\n\n2\n\n0 1\n\n1 3\n\n0 0\n\n", True),
    ])

    suite.add("17_memory", "many_max_activity_cases",
              case_text([chain_case(MAX_M, MAX_N, MAX_M // (MAX_N - 1)) for _ in range(10)]))

    trap = single_case(6, [(0, 4), (1, 5), (4, 6), (5, 6)])
    assert greedy_cover(6, [(0, 4), (1, 5), (4, 6), (5, 6)]) is not None
    assert int(oracle(trap).strip()) > 1
    suite.add("20_heuristic_trap", "greedy_picks_one_cover", trap)

    suite.skip("16_recursion",
               "the solution is an iterative DP over interval pairs and the statement defines no recursive structure")
    suite.skip("18_precision",
               "all times and bounds are integers and the solution uses exact modular integer arithmetic, so there is no floating point")
    suite.skip("19_collision",
               "the solution indexes arrays by sorted interval position and uses no hash container, so key collisions cannot occur")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
