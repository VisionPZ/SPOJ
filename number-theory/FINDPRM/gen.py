#!/usr/bin/env python3
import random
import sys
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_N = 10000000
MAX_T = 100000
SAMPLE = "3\n2\n4\n7\n"

composite = bytearray(MAX_N + 1)
composite[0:2] = b"\x01\x01"
for value in range(2, int(MAX_N ** 0.5) + 1):
    if composite[value]:
        continue
    start = value * value
    composite[start:MAX_N + 1:value] = b"\x01" * (((MAX_N - start) // value) + 1)
PRIMES = [value for value in range(2, MAX_N + 1) if not composite[value]]


def prime_count(value):
    return bisect_right(PRIMES, value)


def answer(n):
    return prime_count(n) - prime_count(n // 2)


def document(values):
    text = f"{len(values)}\n"
    for value in values:
        text += f"{value}\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        lines.append(str(answer(n)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n1\n2\n"

best_n = MAX_N
best_answer = answer(MAX_N)
for prime in PRIMES:
    candidate = 2 * prime - 1
    if candidate > MAX_N:
        break
    value = answer(candidate)
    if value > best_answer:
        best_answer = value
        best_n = candidate

MAX_INPUT = document([MAX_N] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([best_n] * MAX_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("FINDPRM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n2\n",
    "1\n3\n",
    "1\n4\n",
    "2\n2\n3\n",
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([2, MAX_N]),
    document([MAX_N, 2]),
])
suite.add_many("04_structured", [
    document(list(range(2, 1002))),
    document(list(range(1002, 2, -1))),
    document([5000] * 50),
    document([7, 13, 7, 13, 7, 13]),
    document([100, 101] * 25),
])
middle = PRIMES[bisect_right(PRIMES, 5000000) - 1]
suite.add_many("05_adversarial", [
    document([2 * middle, 2 * middle - 1] * 500),
    document([2 ** 23, 2 ** 23 - 1, 2 ** 23 + 1]),
    document([9999991, 9999990, 9999992, 4999999]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(2, MAX_N) for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 252))
    for index in range(0, len(values), 25):
        yield f"g{index:03d}", document(values[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answer", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 2  3  4 \n",
    "2\r\n5\r\n6\r\n",
    "2\n\n7\n\n8\n\n",
])
suite.add_many("11_state", [
    document([5, 6, 5, 6]),
    document([6, 5, 6, 5]),
    document([9] * 10),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N]),
    document([MAX_N, MAX_N - 1]),
    document([2, 2]),
])
suite.add("13_long_run", "max_repeated", document([MAX_N - 2] * MAX_T))
suite.add("14_extreme", "combined_maxima",
          document([MAX_N] * (MAX_T - 1) + [MAX_N - 1]))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add_many("15_envelope", [
    "2\n5\t6\n",
    "2\r\n8\r\n9\r\n",
])
suite.skip("16_recursion",
           "the algorithm is a flat sieve loop with no recursive call or chain")
suite.add("17_memory", "largest_allocation",
          document(list(range(MAX_N, MAX_N - MAX_T, -1))))
suite.skip("18_precision",
           "all arithmetic is exact integer prime counting, with no floating point")
suite.skip("19_collision",
           "no hashing or keyed container is used anywhere in the algorithm")
suite.skip("20_heuristic_trap",
           "the answer is an exact prime-count difference, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
