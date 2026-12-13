#!/usr/bin/env python3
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

SAMPLE = "1\n2\n"


def valid(length):
    equal_end = 3
    different_end = 0
    for _ in range(1, length):
        equal_end, different_end = (equal_end + different_end,
                                    2 * equal_end + different_end)
    return equal_end + different_end


def brute(length):
    total = 0
    for letters in itertools.product("XYZ", repeat=length):
        if all(len(set(letters[index:index + 3])) < 3
               for index in range(length - 2)):
            total += 1
    return total


for length in range(1, 9):
    assert valid(length) == brute(length), length


def oracle(text):
    tokens = text.split()
    return "\n".join(str(valid(int(tokens[1 + index])))
                     for index in range(int(tokens[0]))) + "\n"


assert oracle(SAMPLE) == "9\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


MAX_INPUT = document([30] * 29 + [29])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([30] * 30)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAIN113", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1, 2]),
    document([2, 2]),
    document([3, 2]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([30]),
    document([1, 30]),
    document([29, 30]),
    document([30, 30]),
])
suite.add_many("04_structured", [
    document(list(range(1, 31))),
    document(list(range(30, 0, -1))),
    document([30 if index % 2 == 0 else 1 for index in range(30)]),
])
suite.add_many("05_adversarial", [
    document([30, 29] * 15),
    document([29, 30] * 15),
    document([1, 2, 3] * 10),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 30) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 31, 3):
        yield f"n{start:02d}", document(list(range(start, min(start + 3, 31))))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "near_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n",
    "1\r\n2\r\n",
    "\n1\n\n2\n\n",
])
suite.add_many("11_state", [
    document([30, 1, 30]),
    document([1, 30, 1, 30]),
])
suite.add("12_numeric", "largest_length", document([30, 30, 30]))
suite.add("13_long_run", "repeat_near_max", document([29] * 30))
suite.add("14_extreme", "combined_maxima", document([30, 1] * 14 + [30, 2]))
suite.add("15_envelope", "no_final_newline", "1\n3", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t\n\t2\n")
suite.skip("16_recursion", "the dynamic program is iterative over lengths, with no recursion")
suite.skip("17_memory", "only two 64-bit counters per length are stored")
suite.skip("18_precision", "counts are exact integers below 3^30, far inside 64-bit")
suite.skip("19_collision", "no hashing or associative container is used anywhere")
suite.skip("20_heuristic_trap", "the recurrence counts every prefix exactly, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
