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

SAMPLE = "2\n1\n2\n"
MAX_N = 10 ** 18
MAX_T = 10 ** 6


def answer(n):
    return (3 * n) % 11


def brute(n):
    power = 1
    for _ in range(n):
        power = power * 34 % 11
    base = (power + 30 * n + 32) % 11
    return 0 if base == 0 else 11 - base


for n in range(1, 200):
    assert answer(n) == brute(n), n


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(count):
        lines.append(str(answer(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n6\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([MAX_N] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([7] * MAX_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CRZYSMKR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([10]),
    document([11]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([12]),
    document([22]),
    document([99]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([index % 11 + 1 for index in range(1000)]),
    document([MAX_N - index for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([7, 18, 29, 40]),
    document([11, 22, 33, 44]),
    document([MAX_N, MAX_N - 1, MAX_N - 2]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_N) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_digit_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 2 \n",
    "2\r\n1\r\n2\r\n",
    "2\n1\t2\n",
])
suite.add("10_format", "no_final_newline", "2\n1\n2", raw=True)
suite.add_many("11_state", [
    document([1, 1]),
    document([11, 11]),
    document([1, 2, 1, 2]),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N - 1, MAX_N - 2, MAX_N - 3]),
    document([MAX_N - 5]),
])
suite.add("13_long_run", "many_values", document([index % 1000 + 1 for index in range(200000)]))
suite.add("14_extreme", "alternating_maxima", document(
    [MAX_N if index % 2 == 0 else 1 for index in range(MAX_T)]))
suite.add_many("15_envelope", [
    "2\n0001\n0002\n",
    "3\n 7 \n 17 \n 27 \n",
])
suite.add("15_envelope", "crlf_lines", "1\r\n7\r\n")
suite.skip("16_recursion", "no recursion or search depth exists in a closed-form modular computation")
suite.skip("17_memory", "constant memory: one 64-bit value and fixed output buffer only")
suite.skip("18_precision", "all intermediate values stay below 2^64 and the modulo is exact")
suite.skip("19_collision", "no hashing, set or map is used, so key collisions cannot occur")
suite.skip("20_heuristic_trap", "the closed form (3*N) mod 11 is exact, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
