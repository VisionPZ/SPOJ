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

SAMPLE = "4\n6\n8\n43\n5\n"
MAX_DIGITS = 200
LENGTH_200 = [1604, 3208, 4804, 6404, 7911, 9129, 9608, 9913]
_answer_cache = {}


def shortest(x):
    if x in _answer_cache:
        return _answer_cache[x]
    eight = [0] * (MAX_DIGITS + 1)
    six = [0] * (MAX_DIGITS + 1)
    power = [0] * (MAX_DIGITS + 1)
    power[0] = 1 % x
    for index in range(1, MAX_DIGITS + 1):
        eight[index] = (eight[index - 1] * 10 + 8) % x
        six[index] = (six[index - 1] * 10 + 6) % x
        power[index] = (power[index - 1] * 10) % x
    answer = None
    for length in range(1, MAX_DIGITS + 1):
        for eights in range(length + 1):
            sixes = length - eights
            if (eight[eights] * power[sixes] + six[sixes]) % x == 0:
                answer = "8" * eights + "6" * sixes
                break
        if answer is not None:
            break
    _answer_cache[x] = answer
    return answer


def naive(x, max_length):
    for length in range(1, max_length + 1):
        for eights in range(length + 1):
            value = int("8" * eights + "6" * (length - eights))
            if value % x == 0:
                return "8" * eights + "6" * (length - eights)
    return None


for check in range(2, 61):
    reference = naive(check, 25)
    found = shortest(check)
    assert (found if found is not None and len(found) <= 25 else None) == reference, check


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        x = int(tokens[position])
        position += 1
        found = shortest(x)
        lines.append(found if found is not None else "-1")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n8\n86\n-1\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{x}\n" for x in cases)


MAX_INPUT = document([9999] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_X = LENGTH_200 * 2 + LENGTH_200[:4]
MAX_OUTPUT = document(MAX_OUTPUT_X)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 20 * (MAX_DIGITS + 1)

suite = Suite("LUCKYNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([9]),
])
suite.add_many("03_boundary", [
    document([9999]),
    document([9998]),
    document([9997]),
    document([5]),
])
suite.add_many("04_structured", [
    document(list(range(102, 122))),
    document(list(range(9999, 9979, -1))),
    document([43] * 20),
    document([6, 6, 66, 66, 666, 8, 8, 88, 86, 86]),
])
suite.add_many("05_adversarial", [
    document([10]),
    document([100]),
    document([20]),
    document([1604, 7911, 9913]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(2, 9999) for _ in range(rng.randint(1, 20))]),
    seeds=32, per_seed=2)


def exhaustive_blocks():
    values = list(range(2, 102))
    for index in range(0, len(values), 20):
        yield f"g{index:03d}", document(values[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_largest", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_200_digit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 6 \n 8 \n 43 \n 5 \n",
    "4\r\n6\r\n8\r\n43\r\n5\r\n",
    "4\n6 8\n43\n5\n",
    "\n\n4\n\n6\n8\n\n43\n5\n\n",
])
suite.add_many("11_state", [
    document([6, 6]),
    document([1604, 1604]),
    document([5, 5]),
    document([43, 5]),
])
suite.add_many("12_numeric", [
    document([9999, 9998, 9997, 9996]),
    document([2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192]),
    document([9999, 5000, 2500, 1250, 625]),
    document([9973]),
])
suite.add("13_long_run", "twenty_1604", document([1604] * 20))
suite.add("14_extreme", "largest_and_longest",
          document([9999, 1604, 9998, 3208, 9999, 4804, 9997, 6404,
                    9996, 7911, 9995, 9129, 9994, 9608, 9993, 9913,
                    9992, 1604, 9991, 3208]))
suite.add("15_envelope", "no_final_newline", "1\n43", raw=True)
suite.add("15_envelope", "tabs", "2\n43\t5\n")
suite.add("15_envelope", "leading_zeros", "2\n0043\n0005\n")
suite.add("15_envelope", "trailing_spaces", "2\n43 \n5 \n")
suite.skip("16_recursion", "the search is a flat loop over length and eights count, no recursion")
suite.skip("17_memory", "the state is three arrays of 201 longs, a few kilobytes in total")
suite.skip("18_precision", "all arithmetic is exact integer modular arithmetic, no floating point")
suite.skip("19_collision", "no hashing or keyed containers, only direct modular indices")
suite.skip("20_heuristic_trap", "the enumeration is exhaustive over every length and split")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
