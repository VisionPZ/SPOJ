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

SAMPLE = "2\n1\n7\n"
MAX_N = 40


def tiling_count(n):
    ways = [0] * (n + 1)
    ways[0] = 1
    for length in range(1, n + 1):
        ways[length] = ways[length - 1]
        if length >= 4:
            ways[length] += ways[length - 4]
    return ways[n]


def brute_tilings(n):
    grid = [[False] * n for _ in range(4)]

    def fill():
        for row in range(4):
            for col in range(n):
                if grid[row][col]:
                    continue
                total = 0
                if row == 0 and all(not grid[k][col] for k in range(4)):
                    for k in range(4):
                        grid[k][col] = True
                    total += fill()
                    for k in range(4):
                        grid[k][col] = False
                if col + 4 <= n and all(not grid[row][col + k] for k in range(4)):
                    for k in range(4):
                        grid[row][col + k] = True
                    total += fill()
                    for k in range(4):
                        grid[row][col + k] = False
                return total
        return 1

    return fill()


for length in range(1, 9):
    assert tiling_count(length) == brute_tilings(length), length

WAY = [tiling_count(n) for n in range(MAX_N + 1)]
LIMIT = WAY[MAX_N]
composite = [False] * (LIMIT + 1)
composite[0] = composite[1] = True
for value in range(2, LIMIT + 1):
    if not composite[value]:
        for multiple in range(value * 2, LIMIT + 1, value):
            composite[multiple] = True
PRIMES = [0] * (LIMIT + 1)
for value in range(1, LIMIT + 1):
    PRIMES[value] = PRIMES[value - 1] + (0 if composite[value] else 1)

assert WAY[7] == 5 and PRIMES[5] == 3


def oracle(text):
    tokens = text.split()
    lines = [str(PRIMES[WAY[int(tokens[1 + index])]]) for index in range(int(tokens[0]))]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n3\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{n}\n" for n in cases)


MAX_INPUT = document([MAX_N] * 20)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([MAX_N - 1] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("PPBRJB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([1, MAX_N]),
    document([MAX_N - 1, MAX_N]),
])
suite.add_many("04_structured", [
    document(list(range(1, 6))),
    document(list(range(5, 0, -1))),
    document([7, 7, 7, 7]),
])
suite.add_many("05_adversarial", [
    document([MAX_N, MAX_N - 1] * 10),
    document(list(range(1, 21))),
    document(list(range(MAX_N, MAX_N - 20, -1))),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_N) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(1, MAX_N + 1))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
MAX_INPUT_ALT = document([MAX_N] * 19 + [MAX_N - 1])
suite.add("08_max_input", "nineteen_maxima", MAX_INPUT_ALT, expected=oracle(MAX_INPUT_ALT))
suite.add("09_max_output", "twenty_maxima", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 7 \n",
    "2\r\n1\r\n7\r\n",
])
suite.add_many("11_state", [
    document([5, 5]),
    document([5, MAX_N]),
])
suite.add("12_numeric", "top_values", document([MAX_N - 2, MAX_N - 1, MAX_N]))
suite.add("13_long_run", "nineteen_maxima_run", document([MAX_N] * 19))
suite.add("14_extreme", "maxima_and_minimum", document([MAX_N] * 19 + [1]))
suite.add("15_envelope", "no_final_newline", "2\n1\n7", raw=True)
suite.add("15_envelope", "tabs", "2\t1\t7\n")
suite.skip("16_recursion", "the recurrence is a four-term floor loop over at most forty steps")
suite.skip("17_memory", "the whole state is one array of forty-one counters")
suite.skip("18_precision", "all arithmetic is exact small integer addition")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the dynamic program is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
