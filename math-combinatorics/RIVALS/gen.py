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
LIMIT = 1000000
MAX_T = 1000
SAMPLE = "3\n1 3\n2 4\n5 3\n"

_fact = [1] * (2 * LIMIT + 1)
for _i in range(1, 2 * LIMIT + 1):
    _fact[_i] = _fact[_i - 1] * _i % MOD
_inv_fact = [1] * (2 * LIMIT + 1)
_inv_fact[2 * LIMIT] = pow(_fact[2 * LIMIT], MOD - 2, MOD)
for _i in range(2 * LIMIT, 0, -1):
    _inv_fact[_i - 1] = _inv_fact[_i] * _i % MOD


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        x = int(tokens[position])
        y = int(tokens[position + 1])
        position += 2
        lines.append(str(_fact[x + y] * _inv_fact[x] % MOD * _inv_fact[y] % MOD))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n15\n56\n"


def document(cases):
    text = f"{len(cases)}\n"
    for x, y in cases:
        text += f"{x} {y}\n"
    return text


MAX_INPUT = document([(LIMIT, LIMIT)] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CANDIDATES = [
    document([(LIMIT, LIMIT - 1)] * MAX_T),
    document([(LIMIT - 1, LIMIT)] * MAX_T),
    document([(LIMIT - 1, LIMIT - 1)] * MAX_T),
    document([(999983, 999979)] * MAX_T),
]
MAX_OUTPUT = max(MAX_OUTPUT_CANDIDATES, key=lambda text: len(oracle(text)))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
MAX_INPUT_BYTES = len(MAX_INPUT.encode("ascii"))
MAX_OUTPUT_BYTES = max(len(MAX_INPUT_EXPECTED),
                      max(len(oracle(text)) for text in MAX_OUTPUT_CANDIDATES))

suite = Suite("RIVALS", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(1, 0)]),
    document([(1, 1)]),
    document([(2, 3)]),
    document([(3, 2)]),
    document([(0, 2)]),
    document([(2, 0)]),
])
suite.add_many("03_boundary", [
    document([(0, LIMIT)]),
    document([(LIMIT, 0)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT, LIMIT - 2)]),
    document([(LIMIT - 1, LIMIT)]),
    document([(LIMIT, LIMIT - 1)]),
    document([(LIMIT, 1)]),
])
suite.add_many("04_structured", [
    document([(index, 100) for index in range(200)]),
    document([(100, index) for index in range(200)]),
    document([(index, index) for index in range(200)]),
    document([(7, 7)] * 50),
    document([(index % 2, index % 3) for index in range(100)]),
    document([(5, 5), (5, 5), (5, 5)]),
])
suite.add_many("05_adversarial", [
    document([(LIMIT, 0) if index % 2 == 0 else (0, LIMIT) for index in range(MAX_T)]),
    document([(LIMIT, LIMIT - 3)] * MAX_T),
    document([(1, LIMIT)] * MAX_T),
    document([(LIMIT - index % 7, index % 7) for index in range(MAX_T)]),
])


def random_block(rng, count):
    return document([(rng.randint(0, LIMIT), rng.randint(0, LIMIT))
                     for _ in range(rng.randint(1, count))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(x, y) for x in range(6) for y in range(6)]
    for index in range(0, len(pairs), 12):
        yield f"g{index:03d}", document(pairs[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_expected", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0  0 \n",
    "1\n\t7 \t8\n",
    "2\n1  2\n3   4\n",
    "1\n 5 5 ",
])
suite.add_many("11_state", [
    document([(3, 4), (3, 4)]),
    document([(3, 4), (4, 3)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT), (LIMIT, 0), (0, LIMIT)]),
    document([(LIMIT - 1, LIMIT - 1), (LIMIT, LIMIT - 1)]),
])
suite.add("13_long_run", "half_max_repeated",
          document([(LIMIT // 2, LIMIT // 2)] * MAX_T))
suite.add("14_extreme", "alternating_extremes",
          document([(LIMIT, LIMIT), (0, 0)] * (MAX_T // 2)))
suite.add("15_envelope", "no_final_newline", "2\n1 2\n3 4", raw=True)
suite.add("15_envelope", "tabs", "1\n\t9\t10\n")
suite.add("15_envelope", "crlf", "1\r\n11 12\r\n")
suite.add("15_envelope", "leading_zeros", "1\n000007 0009\n")
suite.skip("16_recursion", "the solution is a flat iterative loop with no recursion")
suite.skip("17_memory", "the maximum-input case already drives the fullest table")
suite.skip("18_precision", "all arithmetic is exact integer modular arithmetic")
suite.skip("19_collision", "no hashing or keyed lookup is used in the computation")
suite.skip("20_heuristic_trap", "the binomial closed form is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
