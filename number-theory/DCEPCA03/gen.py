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

LIMIT = 10000
SAMPLE = "2\n3\n10\n"


def phi_by_trial_division(value):
    result = value
    remainder = value
    divisor = 2
    while divisor * divisor <= remainder:
        if remainder % divisor == 0:
            while remainder % divisor == 0:
                remainder //= divisor
            result = result // divisor * (divisor - 1)
        divisor += 1
    if remainder > 1:
        result = result // remainder * (remainder - 1)
    return result


PHI = [0] + [phi_by_trial_division(value) for value in range(1, LIMIT + 1)]
PREFIX = [0] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    PREFIX[value] = PREFIX[value - 1] + PHI[value]


def oracle(text):
    tokens = [int(token) for token in text.split()]
    case_count = tokens[0]
    return "".join(str(PREFIX[query] ** 2) + "\n" for query in tokens[1:1 + case_count])


assert oracle(SAMPLE) == "16\n1024\n"
assert PREFIX[1] ** 2 == 1
assert PREFIX[4] ** 2 == 36


def document(queries):
    return f"{len(queries)}\n" + "".join(f"{query}\n" for query in queries)


MAX_INPUT = document([LIMIT] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

suite = Suite("DCEPCA03", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([2, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([1, LIMIT]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 51))),
    document(list(range(50, 0, -1))),
    document([7] * 50),
])
suite.add_many("05_adversarial", [
    document([LIMIT, LIMIT - 1] * 25),
    document([LIMIT, 1] * 25),
    document([LIMIT - 1, LIMIT, 1] * 16 + [LIMIT, LIMIT - 1]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(3, 43))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_near_max", document([LIMIT - 1] * 50))
suite.add_many("10_format", [
    " 2 \n 3 \n 10 \n",
    "2\r\n3\r\n10\r\n",
])
suite.add_many("11_state", [
    document([7, 7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "near_max_mix", document([LIMIT] * 49 + [1]))
suite.add("13_long_run", "two_long_runs", document([LIMIT] * 25 + [LIMIT - 1] * 25))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 48 + [LIMIT - 2, LIMIT - 3]))
suite.add("15_envelope", "no_final_newline", "2\n3\n10", raw=True)
suite.add("15_envelope", "tabs", "2\n3\t10\n")
suite.add("15_envelope", "leading_zeros_crlf", "2\r\n0003\r\n0010\r\n")
suite.skip("16_recursion", "the totient sieve and the prefix sums are iterative loops")
suite.skip("17_memory", "the largest table holds 10001 integers, far below the memory limit")
suite.add("18_precision", "int32_boundary", document([400, 1000, 5000, LIMIT]))
suite.skip("19_collision", "the solution indexes arrays directly and uses no hashing")
suite.skip("20_heuristic_trap", "the double sum factors exactly into a squared prefix sum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
