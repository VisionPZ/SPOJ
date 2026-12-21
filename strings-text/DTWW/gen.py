#!/usr/bin/env python3
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "DTWW"
SAMPLE = "1 2\nhello     word\n2 2\nracing club\n-1 -1\n"


def minimum_lines(lengths, width):
    count = len(lengths)
    prefix = [0] * (count + 1)
    for index, length in enumerate(lengths):
        prefix[index + 1] = prefix[index] + length
    unreachable = 10 ** 9
    dp = [unreachable] * (count + 1)
    dp[0] = 0
    window = deque()
    first_valid = 0
    for end in range(1, count + 1):
        start = end - 1
        while window and dp[window[-1]] >= dp[start]:
            window.pop()
        window.append(start)
        while first_valid < end and prefix[end] - prefix[first_valid] + (end - first_valid - 1) > width:
            first_valid += 1
        while window and window[0] < first_valid:
            window.popleft()
        if window:
            dp[end] = dp[window[0]] + 1
    return dp[count]


def answer(lengths, line_limit):
    low = max(lengths)
    high = sum(lengths) + len(lengths) - 1
    while low < high:
        width = (low + high) // 2
        if minimum_lines(lengths, width) <= line_limit:
            high = width
        else:
            low = width + 1
    return low


def parse(text):
    tokens = text.split()
    cases = []
    index = 0
    while index < len(tokens):
        line_limit = int(tokens[index])
        word_count = int(tokens[index + 1])
        index += 2
        if line_limit == -1 and word_count == -1:
            break
        words = tokens[index:index + word_count]
        index += word_count
        cases.append((line_limit, [len(word) for word in words]))
    return cases


def oracle(text):
    return "".join(f"{answer(lengths, limit)}\n" for limit, lengths in parse(text))


def brute_answer(lengths, line_limit):
    width = max(lengths)
    while True:
        lines = 0
        index = 0
        while index < len(lengths):
            current = lengths[index]
            index += 1
            while index < len(lengths) and current + 1 + lengths[index] <= width:
                current += 1 + lengths[index]
                index += 1
            lines += 1
        if lines <= line_limit:
            return width
        width += 1


def make_case(line_limit, lengths, spacing=1):
    words = ["a" * length for length in lengths]
    return f"{line_limit} {len(words)}\n" + (" " * spacing).join(words) + "\n"


def random_block(rng, per_seed):
    length = rng.randint(1, per_seed)
    limit = rng.randint(1, length)
    lengths = [rng.randint(1, 25) for _ in range(length)]
    return make_case(limit, lengths, rng.choice([1, 1, 3])) + "-1 -1\n"


def exhaustive_inputs():
    cases = []
    for count in (1, 2, 3):
        for mask in range(3 ** count):
            lengths = []
            value = mask
            for _ in range(count):
                lengths.append(value % 3 + 1)
                value //= 3
            for limit in range(1, count + 1):
                cases.append(make_case(limit, lengths))
    return [("small_space", "".join(cases) + "-1 -1\n")]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=2600000, max_output_bytes=8)

    assert oracle(SAMPLE) == "10\n6\n"
    rng = random.Random(99)
    for _ in range(300):
        count = rng.randint(1, 20)
        lengths = [rng.randint(1, 10) for _ in range(count)]
        limit = rng.randint(1, count)
        assert answer(lengths, limit) == brute_answer(lengths, limit)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_word_one_line", make_case(1, [1]) + "-1 -1\n")
    suite.add("02_tiny", "one_word_many_lines", make_case(10 ** 8, [24]) + "-1 -1\n")
    suite.add("02_tiny", "two_words_one_line", make_case(1, [1, 1]) + "-1 -1\n")

    suite.add("03_boundary", "line_limit_one", make_case(1, [25, 25, 25]) + "-1 -1\n")
    suite.add("03_boundary", "line_limit_max", make_case(10 ** 8, [1] * 100000) + "-1 -1\n")

    suite.add("04_structured", "all_same_length", make_case(5, [7] * 100) + "-1 -1\n")
    suite.add("04_structured", "increasing", make_case(10, list(range(1, 101))) + "-1 -1\n")
    suite.add("04_structured", "decreasing", make_case(10, list(range(100, 0, -1))) + "-1 -1\n")
    suite.add("04_structured", "alternating", make_case(20, [1, 25] * 50) + "-1 -1\n")

    suite.add("05_adversarial", "mid_range_answer",
              make_case(50000, [25] * 100000) + "-1 -1\n")
    suite.add("05_adversarial", "single_line_huge", make_case(1, [23] * 100000) + "-1 -1\n")

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "maximum_words_one_line",
              make_case(1, [25] * 100000) + "-1 -1\n")
    suite.add("09_max_output", "seven_digit_answer",
              make_case(1, [24] * 100000) + "-1 -1\n")

    suite.add("10_format", "extra_spaces", "1  2\nhello     word\n-1  -1\n")
    suite.add("10_format", "blank_lines", "\n1 2\nhello word\n\n-1 -1\n")
    suite.add("10_format", "carriage_returns",
              "1 2\r\nhello word\r\n-1 -1\r\n")
    suite.add("10_format", "many_spaces_between_words",
              "2 3\na     a     a\n-1 -1\n")

    suite.add("11_state", "same_case_twice",
              make_case(2, [3, 3, 3]) * 2 + "-1 -1\n")
    suite.add("11_state", "mixed_blocks",
              make_case(1, [5, 5]) + make_case(3, [1, 2, 3]) + make_case(1, [5, 5]) + "-1 -1\n")

    suite.add("12_numeric", "max_width_two_lines",
              make_case(2, [25] * 100000) + "-1 -1\n")
    suite.add("12_numeric", "width_exactly_word", make_case(1, [25]) + "-1 -1\n")

    suite.add("13_long_run", "maximum_repeated",
              make_case(50000, [25] * 100000) + make_case(2, [25] * 100000) + "-1 -1\n")

    suite.add("14_extreme", "combined_maxima",
              make_case(10 ** 8, [25] * 100000) + "-1 -1\n")

    suite.add("15_envelope", "no_trailing_newline",
              "1 2\nhello word\n-1 -1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0001 0002\nhello word\n-1 -1\n")
    suite.add("15_envelope", "tabs", "1\t2\nhello\tword\n-1\t-1\n")
    suite.add("15_envelope", "one_token_per_line",
              "1\n2\nhello\nword\n-1\n-1\n")
    suite.add("15_envelope", "crlf_trailing_spaces",
              "1 2  \r\nhello word  \r\n-1 -1\r\n")

    suite.add("17_memory", "maximum_words",
              make_case(99999, [25] * 100000) + "-1 -1\n")

    suite.skip("16_recursion",
               "the solution is a loop over words and a binary search; there is no recursion")
    suite.skip("18_precision",
               "all lengths are integers and no division of values is compared; no floating point")
    suite.skip("19_collision",
               "the solution stores word lengths in a plain array; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the greedy line count is optimal for a fixed width, so the binary search is exact")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
