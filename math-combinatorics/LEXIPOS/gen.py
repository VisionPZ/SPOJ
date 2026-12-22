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

CODE = "LEXIPOS"
MAX_N = 10 ** 100
SAMPLE = """7
1 1
11 2
215 211
215 215
215 26
215 99
1000000000 999999999
"""
SAMPLE_OUTPUT = """1
4
126
130
135
215
1000000000
"""


def brute_rank(upper, value):
    ordered = sorted(range(1, upper + 1), key=str)
    return ordered.index(value) + 1


def rank(upper, value):
    total = 0
    upper_text = str(upper)
    value_text = str(value)
    upper_length = len(upper_text)
    value_length = len(value_text)
    for length in range(1, upper_length + 1):
        lowest = 10 ** (length - 1)
        highest = min(upper, 10 ** length - 1)
        if lowest > highest:
            continue
        if length < value_length:
            ceiling = min(highest, int(value_text[:length]))
        elif length == value_length:
            ceiling = min(highest, value - 1)
        else:
            ceiling = min(highest, value * 10 ** (length - value_length) - 1)
        if ceiling >= lowest:
            total += ceiling - lowest + 1
    return total + 1


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        upper = int(tokens[cursor])
        value = int(tokens[cursor + 1])
        cursor += 2
        answers.append(str(rank(upper, value)))
    return "\n".join(answers) + "\n"


def block(pairs):
    return str(len(pairs)) + "\n" + "".join(f"{upper} {value}\n" for upper, value in pairs)


def random_pair(rng):
    if rng.random() < 0.08:
        upper = MAX_N
    else:
        digits = rng.randint(1, 100)
        upper = rng.randint(10 ** (digits - 1), 10 ** digits - 1)
    style = rng.random()
    if style < 0.5:
        value = rng.randint(1, upper)
    elif style < 0.75:
        lowest = max(1, 10 ** (len(str(upper)) - 1))
        value = rng.randint(lowest, upper)
    else:
        text = str(upper)
        cut = rng.randint(1, len(text))
        value = min(int(text[:cut]), upper)
        value = max(value, 1)
    return upper, value


assert oracle(SAMPLE) == SAMPLE_OUTPUT
for upper in range(1, 120):
    for value in range(1, upper + 1):
        assert rank(upper, value) == brute_rank(upper, value)
for seed in range(60):
    rng = random.Random(seed)
    upper = rng.randint(1, 2000)
    value = rng.randint(1, upper)
    assert rank(upper, value) == brute_rank(upper, value)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=20404, max_output_bytes=10200)

suite.sample(SAMPLE)

suite.add("02_tiny", "one", "1\n1 1\n")
suite.add("02_tiny", "two", "1\n2 2\n")
suite.add("02_tiny", "pair_low", "2\n1 1\n2 1\n")
suite.add("02_tiny", "powers", "3\n9 9\n10 1\n10 10\n")
suite.add("02_tiny", "ten", "1\n10 10\n")

suite.add("03_boundary", "max_n_first", block([(MAX_N, 1)]))
suite.add("03_boundary", "max_n_last", block([(MAX_N, MAX_N)]))
suite.add("03_boundary", "max_n_below", block([(MAX_N, MAX_N - 1)]))
suite.add("03_boundary", "ten_to_ninety_nine", block([(MAX_N, 10 ** 99)]))
suite.add("03_boundary", "hundred_digits", block([(10 ** 99, 10 ** 99)]))
suite.add("03_boundary", "hundred_digits_below", block([(10 ** 99 - 1, 10 ** 99 - 1)]))
suite.add("03_boundary", "single_digits", block([(9, 9), (10, 10), (99, 99), (100, 100)]))

suite.add("04_structured", "ascending_values",
          block([(MAX_N, index) for index in range(1, 101)]))
suite.add("04_structured", "descending_values",
          block([(MAX_N, MAX_N - index) for index in range(100)]))
suite.add("04_structured", "all_equal",
          block([(99999999999999999999, 99999999999999999999)] * 100))
suite.add("04_structured", "powers_of_ten",
          block([(MAX_N, 10 ** exponent) for exponent in range(100)]))
suite.add("04_structured", "alternating",
          block([(MAX_N, 10 ** 50 + index) if index % 2 == 0 else (MAX_N, index + 1)
                 for index in range(100)]))

suite.add("05_adversarial", "deepest_chain", block([(MAX_N, MAX_N)] * 100))
suite.add("05_adversarial", "all_nines", block([(MAX_N, 10 ** 100 - 1)] * 100))
suite.add("05_adversarial", "prefix_walk",
          block([(MAX_N, 10 ** (index % 100) + 1) for index in range(100)]))
suite.add("05_adversarial", "near_upper",
          block([(MAX_N, MAX_N - index * 97) for index in range(100)]))
suite.add("05_adversarial", "short_value_long_upper",
          block([(MAX_N - 1, index + 1) for index in range(100)]))

for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    items = [random_pair(rng) for _ in range(200)]
    suite.add("06_random", f"s{seed:02d}a", block(items[:100]), seed=seed)
    suite.add("06_random", f"s{seed:02d}b", block(items[100:]), seed=seed)


def exhaustive_blocks():
    pairs = [(upper, value) for upper in range(1, 31) for value in range(1, upper + 1)]
    for start in range(0, len(pairs), 100):
        yield f"c{start // 100:02d}", block(pairs[start:start + 100])


suite.exhaustive_cases(exhaustive_blocks)

rng = random.Random(808)
max_values = [rng.randint(10 ** 99, MAX_N - 1) for _ in range(100)]
suite.add("08_max_input", "hundred_lines", block([(MAX_N, value) for value in max_values]))

suite.add("09_max_output", "long_answers",
          block([(MAX_N, MAX_N - 1 - index) for index in range(100)]))

suite.add("10_format", "blank_after_count", "1\n\n1 1\n", raw=True)
suite.add("10_format", "spare_spaces", " 1 \n 11 2 \n", raw=True)
suite.add("10_format", "carriage_returns", "2\r\n11 2\r\n215 215\r\n", raw=True)
suite.add("10_format", "blank_between_cases", "3\n1 1\n\n11 2\n\n215 26\n", raw=True)
suite.add("10_format", "leading_zeros", "1\n0000001 0000001\n", raw=True)

suite.add("11_state", "identical_block", block([(215, 26)] * 100))
suite.add("11_state", "mixed_block", block([(215, 26), (11, 2)] * 50))
suite.add("11_state", "growing_block",
          block([(10 ** 40 + index, index + 1) for index in range(100)]))

suite.add("12_numeric", "signed_64_edges",
          block([(2 ** 63 - 1, 2 ** 63 - 1), (2 ** 63, 2 ** 63),
                 (2 ** 64 - 1, 2 ** 64 - 1), (10 ** 18, 10 ** 18)]))
suite.add("12_numeric", "billion_edges",
          block([(10 ** 9, 1), (10 ** 9, 10 ** 9), (10 ** 9 + 1, 10 ** 9),
                 (999999999, 999999999)]))
suite.add("12_numeric", "max_edges",
          block([(MAX_N, MAX_N), (MAX_N, MAX_N - 1), (MAX_N, 10 ** 99),
                 (MAX_N, 10 ** 99 - 1), (MAX_N, 2), (MAX_N, 1)]))

suite.add("13_long_run", "max_repeated", block([(MAX_N, 10 ** 99)] * 100))

suite.add("14_extreme", "combined_maxima",
          block([(MAX_N, MAX_N - 2 * index - 1) for index in range(100)]))

suite.add("15_envelope", "no_newline", "1\n11 2", raw=True)
suite.add("15_envelope", "tabs", "1\n11\t2\n", raw=True)
suite.add("15_envelope", "crlf_pair", "1\r\n11 2\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n11 2   \n", raw=True)
suite.add("15_envelope", "blank_only_separators", "\n\n1\n\n11 2\n\n", raw=True)
suite.add("15_envelope", "huge_single_token",
          "1\n" + str(MAX_N) + " " + str(10 ** 99 + 12345) + "\n")
suite.add("15_envelope", "zero_padded_pair", "2\n0001 0001\n0011 0002\n", raw=True)

suite.add("17_memory", "maximal_buffer",
          block([(MAX_N, 10 ** 99 + index * 1234567) for index in range(100)]))

suite.skip("16_recursion",
           "the solution walks the decimal digits in one flat loop; the statement defines no recursive structure")
suite.skip("18_precision",
           "all values are integers and the rank is counted exactly in decimal; the statement has no floating point")
suite.skip("19_collision",
           "the solution uses no hash container; the statement input is just a list of number pairs")
suite.skip("20_heuristic_trap",
           "the rank is counted exactly from prefix intervals; there is no greedy or approximate choice")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
