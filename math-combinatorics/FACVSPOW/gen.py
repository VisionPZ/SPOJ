#!/usr/bin/env python3
import math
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

SAMPLE = "3\n2\n3\n4\n"
LIMIT = 10**6


def build_answers():
    answers = [0] * (LIMIT + 1)
    a = 2
    log_factorial = 0.0
    compensation = 0.0
    n = 0
    tightest = (1e9, 0, 0)
    while a <= LIMIT:
        n += 1
        term = math.log(n) - compensation
        updated = log_factorial + term
        compensation = (updated - log_factorial) - term
        log_factorial = updated
        while a <= LIMIT and log_factorial > n * math.log(a):
            gap = log_factorial - n * math.log(a)
            if gap < tightest[0]:
                tightest = (gap, a, n)
            answers[a] = n
            a += 1
    return answers, tightest


ANSWERS, TIGHTEST = build_answers()
MARGIN, TIGHT_A, TIGHT_N = TIGHTEST
assert MARGIN > 1e-7
TIGHT_FACTORIAL = math.factorial(TIGHT_N)
assert TIGHT_FACTORIAL > TIGHT_A ** TIGHT_N
assert TIGHT_FACTORIAL // TIGHT_N <= TIGHT_A ** (TIGHT_N - 1)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "".join(f"{ANSWERS[int(token)]}\n" for token in tokens[1:1 + count])


assert oracle(SAMPLE) == "4\n7\n9\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([LIMIT] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT - 1] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FACVSPOW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([2, 3]),
])
suite.add_many("03_boundary", [
    document([999999, 1000000]),
    document([2, 1000000]),
    document([1000000]),
    document([999999]),
    document([2, 2]),
])
suite.add_many("04_structured", [
    document(list(range(2, 202))),
    document(list(range(201, 1, -1))),
    document([7] * 1000),
    document([2, 1000000] * 100),
    document([500000] * 500),
])
suite.add_many("05_adversarial", [
    document([3, 709478, 920394]),
    document([107944, 644367, 3]),
    document([920394, 107944]),
    document([3] * 10),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(2, LIMIT) for _ in range(rng.randint(1, 200))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in (2, 52, 102):
        yield f"b{start:03d}", document(list(range(start, start + 50)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2 \n 3 \n 4 \n",
    "3\r\n2\r\n3\r\n4\r\n",
    "3\n2 3 4\n",
    "\t3\t\n2\t3\t4\n",
])
suite.add_many("11_state", [
    document([5, 5, 5, 5]),
    document([5, 1000000, 5, 1000000]),
    document([1000000, 2, 1000000, 2]),
])
suite.add_many("12_numeric", [
    document([2, 3, 4, 5, 6]),
    document([999983]),
    document([999999, 999998]),
    document([1000000, 999999, 999997]),
])
suite.add("13_long_run", "sequential", document(list(range(2, 100002))))
suite.add("14_extreme", "alternating_extremes", document([2, LIMIT] * 50000))
suite.add("15_envelope", "no_final_newline", "1\n2", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n000002\n000003\n000004\n")
suite.add("15_envelope", "trailing_spaces", "2\n2 \n3 \n")
suite.add("15_envelope", "tabs", "2\n2\t3\n")
suite.add("15_envelope", "crlf", "2\r\n2\r\n3\r\n")
suite.add("15_envelope", "extra_blank", "2\n\n\n2\n\n3\n\n")
suite.skip("16_recursion", "the solution is a flat table scan with no recursion or chain")
suite.add("17_memory", "max_table_touch", document([500000] * 100000))
suite.add_many("18_precision", [
    document([299758]),
    document([451242]),
    document([405899]),
    document([819460]),
    document([299758, 451242]),
])
suite.skip("19_collision", "no hashing, map or keyed lookup exists in the solution")
suite.add_many("20_heuristic_trap", [
    document([2, 4, 100, 1000]),
    document([999983, 999997, 999999, 1000000]),
    document([2, 3, 4, 5, 6, 7, 8, 9]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
