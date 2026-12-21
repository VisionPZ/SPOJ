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

CODE = "BUILDING"
SAMPLE = "4\n2 1 4 4\n"
MAX_HEIGHT = 10000


def brute(heights):
    m = len(heights)
    result = [0] * m
    for left in range(m):
        current = 10 ** 18
        for right in range(left, m):
            current = min(current, heights[right])
            for x in range(left, right + 1):
                result[x] += current
    return result


def oracle(text):
    tokens = [int(token) for token in text.split()]
    m = tokens[0]
    heights = tokens[1:1 + m]
    left = [0] * m
    stack = []
    for index in range(m):
        while stack and heights[stack[-1]] >= heights[index]:
            stack.pop()
        left[index] = stack[-1] + 1 if stack else 0
        stack.append(index)
    right = [0] * m
    stack = []
    for index in range(m - 1, -1, -1):
        while stack and heights[stack[-1]] > heights[index]:
            stack.pop()
        right[index] = stack[-1] - 1 if stack else m - 1
        stack.append(index)
    diff_x = [0] * (m + 1)
    diff_c = [0] * (m + 1)

    def add_range(lo, hi, coef_x, coef_c):
        if lo > hi:
            return
        diff_x[lo] += coef_x
        diff_x[hi + 1] -= coef_x
        diff_c[lo] += coef_c
        diff_c[hi + 1] -= coef_c

    for position in range(m):
        l = left[position]
        r = right[position]
        c1 = heights[position] * (position - l + 1)
        add_range(position, r, -c1, c1 * (r + 1))
        c2 = heights[position] * (r - position + 1)
        add_range(l, position - 1, c2, -c2 * (l - 1))
    answers = []
    running_x = 0
    running_c = 0
    for index in range(m):
        running_x += diff_x[index]
        running_c += diff_c[index]
        answers.append(running_x * index + running_c)
    return " ".join(str(value) for value in answers) + "\n"


def build_input(heights):
    return f"{len(heights)}\n" + " ".join(str(value) for value in heights) + "\n"


def random_block(rng, per_seed):
    length = rng.randint(1, per_seed)
    if rng.random() < 0.5:
        heights = [rng.randint(1, MAX_HEIGHT) for _ in range(length)]
    else:
        bound = rng.choice([2, 3, 5, 10, 100])
        heights = [rng.randint(1, bound) for _ in range(length)]
    return build_input(heights)


def exhaustive_inputs():
    for length in (1, 2, 3):
        for mask in range(3 ** length):
            digits = []
            value = mask
            for _ in range(length):
                digits.append(value % 3 + 1)
                value //= 3
            yield f"m{length}_{''.join(map(str, digits))}", build_input(digits)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=600000, max_output_bytes=1400000)

    assert oracle(SAMPLE) == "5 6 12 10\n"
    rng = random.Random(1234)
    for _ in range(200):
        length = rng.randint(1, 12)
        heights = [rng.randint(1, 5) for _ in range(length)]
        assert oracle(build_input(heights)) == " ".join(map(str, brute(heights))) + "\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_mid", build_input([5]))
    suite.add("02_tiny", "single_max", build_input([MAX_HEIGHT]))
    suite.add("02_tiny", "two_equal", build_input([4, 4]))
    suite.add("02_tiny", "two_rising", build_input([4, 9]))
    suite.add("02_tiny", "two_falling", build_input([9, 4]))

    suite.add("03_boundary", "all_ones", build_input([1] * 1000))
    suite.add("03_boundary", "all_max", build_input([MAX_HEIGHT] * 1000))
    suite.add("03_boundary", "min_then_max", build_input([1, MAX_HEIGHT]))
    suite.add("03_boundary", "max_then_min", build_input([MAX_HEIGHT, 1]))
    suite.add("03_boundary", "one_low_inside", build_input([MAX_HEIGHT] * 500 + [1] + [MAX_HEIGHT] * 500))
    suite.add("03_boundary", "two_valleys", build_input([MAX_HEIGHT, 1, MAX_HEIGHT, 1, MAX_HEIGHT]))

    suite.add("04_structured", "ascending", build_input(list(range(1, 1001))))
    suite.add("04_structured", "descending", build_input(list(range(1000, 0, -1))))
    suite.add("04_structured", "mountain", build_input(list(range(1, 501)) + list(range(500, 0, -1))))
    suite.add("04_structured", "valley", build_input(list(range(500, 0, -1)) + list(range(1, 501))))
    suite.add("04_structured", "sawtooth", build_input([1, MAX_HEIGHT] * 500))
    suite.add("04_structured", "plateaus", build_input([5] * 100 + [3] * 100 + [5] * 100 + [3] * 100))
    suite.add("04_structured", "staircase_blocks", build_input([1, 1, 2, 2, 3, 3, 4, 4] * 100))
    suite.add("04_structured", "single_spike", build_input([1] * 500 + [MAX_HEIGHT] + [1] * 500))

    suite.add("05_adversarial", "strictly_increasing", build_input(list(range(1, MAX_HEIGHT + 1))))
    suite.add("05_adversarial", "strictly_decreasing", build_input(list(range(MAX_HEIGHT, 0, -1))))
    suite.add("05_adversarial", "deep_mountain", build_input(list(range(1, 50001)) + list(range(50000, 0, -1))))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(2024)
    suite.add("08_max_input", "hundred_thousand_heights",
              build_input([rng.randint(9000, MAX_HEIGHT) for _ in range(100000)]))
    suite.add("09_max_output", "tall_uniform", build_input([MAX_HEIGHT] * 100000))

    suite.add("10_format", "extra_spaces", " 4 \n 2   1 4 4 \n")
    suite.add("10_format", "tabs", "4\n2\t1\t4\t4\n")
    suite.add("10_format", "carriage_returns", "4\r\n2 1 4 4\r\n")
    suite.add("10_format", "blank_lines", "\n\n4\n\n2 1 4 4\n\n")

    suite.add("11_state", "repeated_block", build_input([1, 2, 3] * 200))
    suite.add("11_state", "mixed_blocks", build_input([1, 2, 3, 3, 2, 1] * 100))
    suite.add("11_state", "long_plateau_run", build_input([7] * 300 + [1] * 300 + [7] * 300))

    suite.add("12_numeric", "near_max_values", build_input([9999] * 100000))
    suite.add("12_numeric", "all_min_values", build_input([1] * 100000))
    suite.add("12_numeric", "descending_repeated",
              build_input(list(range(MAX_HEIGHT, 0, -1)) * 10))

    suite.add("13_long_run", "max_repeated_ramp",
              build_input(list(range(1, MAX_HEIGHT + 1)) * 10))

    suite.add("14_extreme", "alternating_extremes", build_input([1, MAX_HEIGHT] * 50000))

    rng = random.Random(555)
    suite.add("17_memory", "full_random", build_input([rng.randint(1, MAX_HEIGHT) for _ in range(100000)]))

    suite.add("15_envelope", "no_trailing_newline", "4\n2 1 4 4", raw=True)
    suite.add("15_envelope", "leading_zeros", "0004\n0002 0001 0004 0004\n")
    suite.add("15_envelope", "one_per_line", "4\n2\n1\n4\n4\n")
    suite.add("15_envelope", "crlf_tabs", "4\r\n2\t1\t4\t4\r\n")
    suite.add("15_envelope", "many_blank_lines", "\n\n\n4\n\n\n2 1 4 4\n\n\n")

    suite.skip("16_recursion",
               "the solution uses iterative monotonic stacks; no recursion or call depth exists")
    suite.skip("18_precision",
               "all arithmetic is exact 64-bit integer arithmetic; there is no floating point")
    suite.skip("19_collision",
               "the solution uses arrays indexed by position; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the monotonic-stack sums are exact; the algorithm makes no greedy choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
