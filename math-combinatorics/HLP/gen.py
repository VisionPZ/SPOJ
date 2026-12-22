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

MAX_COMPETITORS = 10 ** 309
MAX_INPUT_BYTES = 8000
MAX_OUTPUT_BYTES = 100

_arrangement_cache = [1, 1, 0, 0, 2]


def arrangement_count(length):
    while len(_arrangement_cache) <= length:
        n = len(_arrangement_cache)
        _arrangement_cache.append(
            (n + 1) * _arrangement_cache[n - 1]
            - (n - 2) * _arrangement_cache[n - 2]
            - (n - 5) * _arrangement_cache[n - 3]
            + (n - 3) * _arrangement_cache[n - 4]
        )
    return _arrangement_cache[length]


def required_arrangements(competitors):
    if competitors < 2:
        return 0
    return competitors if competitors % 2 else competitors - 1


def smallest_length(required):
    length = 1
    while arrangement_count(length) < required:
        length += 1
    return length


def oracle(text):
    answers = []
    for token in text.split():
        competitors = int(token)
        answers.append(str(smallest_length(required_arrangements(competitors))))
    return "\n".join(answers) + ("\n" if answers else "")


def case_text(values):
    return " ".join(str(value) for value in values) + "\n"


def random_block(rng, count):
    values = []
    for _ in range(count):
        digits = rng.choice([1, 1, 2, 3, 6, 12, 18, 40, 100, 200, 309])
        if digits == 1:
            values.append(rng.randint(2, 9))
        else:
            values.append(rng.randint(10 ** (digits - 1), 10 ** digits - 1))
    return case_text(values)


def exhaustive_blocks():
    values = list(range(2, 502))
    for start in range(0, len(values), 250):
        chunk = values[start:start + 250]
        yield f"n{start:04d}", case_text(chunk)


assert arrangement_count(4) == 2
assert arrangement_count(5) == 14
assert arrangement_count(6) == 90
assert oracle("5\n") == "5\n"
assert oracle("89\n") == "6\n"
assert oracle("10309\n") == "9\n"
assert oracle(f"{10 ** 309}\n") == "172\n"
assert oracle(f"{10 ** 309 - 1}\n") == "172\n"
threshold = arrangement_count(171)
assert threshold % 2 == 0
assert oracle(f"{threshold}\n") == "171\n"
assert oracle(f"{threshold + 1}\n") == "172\n"

suite = Suite("HLP", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.add("01_sample", "five", "5\n")
suite.add("01_sample", "eighty_nine", "89\n")
suite.add_many("02_tiny", ["2\n", "3\n", "4\n"])
suite.add_many("03_boundary", [
    case_text([2, MAX_COMPETITORS]),
    case_text([MAX_COMPETITORS - 1, MAX_COMPETITORS]),
    case_text([1024, 2048, 4096, 8192]),
    case_text([10 ** 18, 10 ** 100, 10 ** 308]),
])
suite.add_many("04_structured", [
    case_text(list(range(2, 202))),
    case_text(list(range(201, 1, -1))),
    case_text([500] * 100),
    case_text([500, 500, 501, 501, 502, 502] * 30),
    case_text([2, MAX_COMPETITORS] * 12 + [2]),
])
suite.add_many("05_adversarial", [
    case_text([MAX_COMPETITORS] * 25),
])
suite.random_cases(random_block, seeds=32, per_seed=25)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", case_text([MAX_COMPETITORS - index for index in range(25)]))
suite.add("09_max_output", "full", case_text([MAX_COMPETITORS - 1000 - index for index in range(25)]))
suite.add("10_format", "blank_lines", "\n\n5\n\n", raw=True)
suite.add("10_format", "spare_spaces", "  5   89  \n", raw=True)
suite.add("10_format", "crlf_pair", "5\r\n89\r\n", raw=True)
suite.add("10_format", "repeated", "5\n5\n5\n")
suite.add("10_format", "tabs", "\t5\t89\t\n", raw=True)
suite.add("10_format", "twenty_five_cases", case_text([5, 89] * 12 + [5]))
suite.add("10_format", "first_value_is_case", case_text([25] + list(range(2, 26))))
suite.add("11_state", "same_block", "5\n" * 25)
suite.add("11_state", "mixed_block", "5\n89\n" * 12 + "5\n")
suite.add("11_state", "modulo_block", case_text([index % 500 + 2 for index in range(25)]))
suite.add("12_numeric", "bounds", case_text([MAX_COMPETITORS, MAX_COMPETITORS - 1, MAX_COMPETITORS - 2, 2, 3, 4]))
suite.add("12_numeric", "max_and_min", case_text([MAX_COMPETITORS] * 5 + [2] * 5))
suite.add("12_numeric", "near_ten_thousand", case_text([9999, 10000, 10001]))
suite.add("12_numeric", "arrangement_threshold", case_text([
    threshold - 1, threshold, threshold + 1, threshold + 2,
    arrangement_count(172), arrangement_count(172) + 1,
]))
suite.add("13_long_run", "max_repeated", case_text([MAX_COMPETITORS] * 24 + [MAX_COMPETITORS - 1]))
suite.add("14_extreme", "combined", case_text([MAX_COMPETITORS, MAX_COMPETITORS - 1] * 12 + [MAX_COMPETITORS]))
suite.add("15_envelope", "no_newline", "5", raw=True)
suite.add("15_envelope", "tabs", "5\t89\n", raw=True)
suite.add("15_envelope", "leading_zeros", "0005\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "5   \n", raw=True)
suite.add("15_envelope", "crlf_single", "5\r\n", raw=True)
suite.add("17_memory", "large_buffer", case_text([MAX_COMPETITORS - 2000 - index for index in range(25)]))
suite.skip("16_recursion", "The program evaluates a four-term linear recurrence over big integers; the statement has no recursive structure.")
suite.skip("18_precision", "The program uses exact base-10^9 integer arithmetic; the statement has no floating-point values.")
suite.skip("19_collision", "The program indexes flat arrays and uses no hash container, so key collisions cannot occur.")
suite.skip("20_heuristic_trap", "The program evaluates the exact arrangement count for every length; there is no heuristic choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
