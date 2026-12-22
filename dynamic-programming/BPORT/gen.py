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
CODE = "BPORT"
MAX_PORTS = 20
MAX_DISTANCE = 99999
SAMPLE = "1\n2 4\n0 3\n0 3\n"

try:
    import numpy as np
except ImportError:
    np = None


def count_case_python(distance, ranges):
    dp = [0] * (distance + 1)
    dp[0] = 1
    for lo, hi in ranges:
        ndp = [0] * (distance + 1)
        window = 0
        for s in range(distance + 1):
            if s >= lo:
                window += dp[s - lo]
            if s - hi - 1 >= 0:
                window -= dp[s - hi - 1]
            ndp[s] = window % MOD
        dp = ndp
    return dp[distance]


def count_case(ports, distance, ranges):
    if ports == 0:
        return 1 if distance == 0 else 0
    sum_low = sum(lo for lo, hi in ranges)
    sum_high = sum(hi for lo, hi in ranges)
    if distance < sum_low or distance > sum_high:
        return 0
    if np is None:
        return count_case_python(distance, ranges)
    low = 0
    high = 0
    dp = np.ones(1, dtype=np.int64)
    for lo, hi in ranges:
        new_low = low + lo
        new_high = min(distance, high + hi)
        if new_low > distance:
            return 0
        sums = np.arange(new_low, new_high + 1, dtype=np.int64)
        prefix = np.concatenate((np.zeros(1, dtype=np.int64), np.cumsum(dp) % MOD))
        upper = np.clip(np.minimum(high, sums - lo) - low + 1, 0, dp.size)
        lower = np.clip(np.maximum(low, sums - hi) - low, 0, dp.size)
        dp = (prefix[upper] - prefix[lower]) % MOD
        low = new_low
        high = new_high
    if distance < low or distance > high:
        return 0
    return int(dp[distance - low])


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(test_count):
        ports = int(tokens[position])
        distance = int(tokens[position + 1])
        position += 2
        ranges = []
        for _ in range(ports):
            ranges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        answers.append(str(count_case(ports, distance, ranges)))
    return "\n".join(answers) + "\n"


def case_text(cases):
    lines = [str(len(cases))]
    for ports, distance, ranges in cases:
        lines.append(f"{ports} {distance}")
        for lo, hi in ranges:
            lines.append(f"{lo} {hi}")
    return "\n".join(lines) + "\n"


assert count_case(2, 4, [(0, 3), (0, 3)]) == 3
assert count_case(1, 5, [(5, 5)]) == 1
assert count_case(20, 1, [(0, 1)] * 20) == 20
assert count_case(0, 0, []) == 1


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        ports = rng.randint(1, 10)
        bound = max(0, (MAX_DISTANCE - 20 * ports) // ports)
        ranges = []
        for _ in range(ports):
            lo = rng.randint(0, bound)
            ranges.append((lo, lo + rng.randint(0, 20)))
        sum_low = sum(lo for lo, hi in ranges)
        sum_high = sum(hi for lo, hi in ranges)
        if rng.random() < 0.8 and sum_low <= sum_high:
            distance = rng.randint(sum_low, min(sum_high, MAX_DISTANCE))
        else:
            distance = rng.randint(0, MAX_DISTANCE)
        cases.append((ports, distance, ranges))
    return case_text(cases)


def exhaustive_groups():
    pairs = [(lo, hi) for lo in range(3) for hi in range(lo, 3)]
    yield "no_ports_all", case_text([(0, distance, []) for distance in range(4)])
    yield "one_port_all", case_text(
        [(1, distance, [pair]) for pair in pairs for distance in range(6)])
    yield "two_ports_all", case_text(
        [(2, distance, [first, second])
         for first in pairs for second in pairs for distance in range(6)])


def max_input_block():
    return case_text([(MAX_PORTS, MAX_DISTANCE, [(4999, MAX_DISTANCE)] * MAX_PORTS)] * 99)


def max_output_block():
    return case_text([(MAX_PORTS, 25000 + index * 100, [(0, 2500)] * MAX_PORTS)
                      for index in range(99)])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=24500, max_output_bytes=1089)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "no_ports_zero", case_text([(0, 0, [])]))
    suite.add("02_tiny", "no_ports_nonzero", case_text([(0, 5, [])]))
    suite.add("02_tiny", "one_port_zero", case_text([(1, 0, [(0, 0)])]))
    suite.add("02_tiny", "one_port_fixed", case_text([(1, 5, [(5, 5)])]))
    suite.add("02_tiny", "two_zero_gaps", case_text([(2, 0, [(0, 0), (0, 0)])]))
    suite.add("02_tiny", "two_impossible", case_text([(2, 3, [(0, 0), (0, 0)])]))

    suite.add("03_boundary", "zero_distance",
              case_text([(MAX_PORTS, 0, [(0, 0)] * MAX_PORTS)]))
    suite.add("03_boundary", "single_max", case_text([(1, MAX_DISTANCE, [(MAX_DISTANCE, MAX_DISTANCE)])]))
    suite.add("03_boundary", "full_window", case_text([(1, MAX_DISTANCE, [(0, MAX_DISTANCE)])]))
    suite.add("03_boundary", "max_wide",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, MAX_DISTANCE)] * MAX_PORTS)]))
    suite.add("03_boundary", "binary_max_ports", case_text([(MAX_PORTS, 1, [(0, 1)] * MAX_PORTS)]))
    suite.add("03_boundary", "just_below_sum_high",
              case_text([(3, 8, [(1, 3), (1, 3), (1, 3)])]))
    suite.add("03_boundary", "just_above_sum_high",
              case_text([(3, 10, [(1, 3), (1, 3), (1, 3)])]))
    suite.add("03_boundary", "just_below_sum_low",
              case_text([(3, 2, [(1, 3), (1, 3), (1, 3)])]))

    suite.add("04_structured", "all_equal", case_text([(MAX_PORTS, 140, [(7, 7)] * MAX_PORTS)]))
    suite.add("04_structured", "increasing",
              case_text([(MAX_PORTS, 200, [(index, index + 1) for index in range(MAX_PORTS)])]))
    suite.add("04_structured", "decreasing",
              case_text([(MAX_PORTS, 200, [(19 - index, 20 - index) for index in range(MAX_PORTS)])]))
    suite.add("04_structured", "alternating",
              case_text([(MAX_PORTS, 50000,
                          [(0, MAX_DISTANCE) if index % 2 == 0 else (0, 1)
                           for index in range(MAX_PORTS)])]))
    suite.add("04_structured", "duplicates",
              case_text([(MAX_PORTS, 40, [(3, 5)] * 10 + [(0, 0)] * 10)]))
    suite.add("04_structured", "clustered",
              case_text([(MAX_PORTS, 100, [(index // 4, index // 4 + 10)
                                           for index in range(MAX_PORTS)])]))

    suite.add("05_adversarial", "knapsack_worst",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, 5000)] * MAX_PORTS)]))
    suite.add("05_adversarial", "step_one_dense",
              case_text([(MAX_PORTS, 20, [(0, 1)] * MAX_PORTS)]))
    suite.add("05_adversarial", "step_two",
              case_text([(MAX_PORTS, 40, [(0, 2)] * MAX_PORTS)]))
    suite.add("05_adversarial", "equal_subset_sums",
              case_text([(MAX_PORTS, 99, [(0, 9)] * MAX_PORTS)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_groups)

    suite.add("08_max_input", "many_max_cases", max_input_block())
    suite.add("09_max_output", "many_large_answers", max_output_block())

    suite.add("10_format", "extra_spaces", "  1 \n 2   4 \n 0  3 \n 0 3 \n")
    suite.add("10_format", "tabs", "1\t\n2\t4\n0\t3\n0\t3\n")
    suite.add("10_format", "carriage_returns", "1\r\n2 4\r\n0 3\r\n0 3\r\n")
    suite.add("10_format", "blank_lines", "\n1\n\n2 4\n\n0 3\n\n0 3\n\n")
    suite.add("10_format", "repeated_cases",
              "3\n2 4\n0 3\n0 3\n2 4\n0 3\n0 3\n2 4\n0 3\n0 3\n")

    base = (2, 4, [(0, 3), (0, 3)])
    other = (3, 6, [(1, 2), (0, 4), (2, 2)])
    suite.add("11_state", "same_case_fifty", case_text([base] * 50))
    suite.add("11_state", "mixed_blocks", case_text([base, other] * 25))
    suite.add("11_state", "distance_changes",
              case_text([(2, distance, [(0, 3), (0, 3)]) for distance in range(0, 6)] * 8))

    suite.add("12_numeric", "huge_high",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, 1000000000)] * MAX_PORTS)]))
    suite.add("12_numeric", "max_low_zero_answer",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(MAX_DISTANCE, MAX_DISTANCE)] * MAX_PORTS)]))
    suite.add("12_numeric", "exact_sum_low",
              case_text([(MAX_PORTS, 190, [(index, index + 1) for index in range(MAX_PORTS)])]))
    suite.add("12_numeric", "exact_sum_high",
              case_text([(MAX_PORTS, 210, [(index, index + 1) for index in range(MAX_PORTS)])]))
    suite.add("12_numeric", "step_equals_target",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, 4999)] * MAX_PORTS)]))
    suite.add("12_numeric", "step_one_over_target",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, 5000)] * 19 + [(0, 5001)])]))

    suite.add("13_long_run", "ninety_nine_heavy",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, 5000)] * MAX_PORTS)] * 99))
    suite.add("14_extreme", "combined_maxima",
              case_text([(MAX_PORTS, MAX_DISTANCE, [(0, MAX_DISTANCE)] * MAX_PORTS)] * 99))

    suite.add("15_envelope", "no_trailing_newline", "1\n2 4\n0 3\n0 3", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n0002 0004\n0000 0003\n0000 0003\n")
    suite.add("15_envelope", "crlf_tabs", "1\r\n2\t4\r\n0\t3\r\n0\t3\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1 \n2 4 \n0 3 \n0 3 \n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n1\n\n\n2 4\n\n0 3\n0 3\n\n", raw=True)
    suite.add("15_envelope", "huge_token",
              "1\n2 4\n" + "0" * 4000 + " 3\n0 3\n", raw=True)

    suite.add("17_memory", "max_table",
              case_text([(MAX_PORTS, MAX_DISTANCE - 1, [(0, MAX_DISTANCE)] * MAX_PORTS)]))

    suite.skip("16_recursion",
               "the solution runs flat loops over ports and subset sums; the statement has no recursive structure")
    suite.skip("18_precision",
               "all arithmetic is exact integer modular counting; the statement has no floating-point values")
    suite.skip("19_collision",
               "the solution indexes flat integer arrays and never uses a hash container")
    suite.skip("20_heuristic_trap",
               "the count is exact dynamic programming; there is no greedy or heuristic choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
