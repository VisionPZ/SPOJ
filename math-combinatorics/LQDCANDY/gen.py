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

SAMPLE = "3\n8\n5\n7\n"
LIMIT = 10 ** 18
MAX_CASES = 100000


def bar_length(n):
    bar = 1
    while bar < n:
        bar <<= 1
    return bar


def split_cost(n, bar):
    if n == 0 or n == bar:
        return 0
    half = bar // 2
    if n <= half:
        return 1 + split_cost(n, half)
    return 1 + split_cost(n - half, half)


def oracle_value(n):
    bar = bar_length(n)
    return bar, split_cost(n, bar)


def brute(n):
    bar = bar_length(n)
    frontier = [(bar,)]
    seen = set(frontier)
    steps = 0
    while True:
        for state in frontier:
            reachable = {0}
            for piece in state:
                reachable |= {s + piece for s in reachable}
            if n in reachable:
                return steps
        nxt = []
        for state in frontier:
            for idx, piece in enumerate(state):
                if piece > 1:
                    new = list(state)
                    new[idx] = piece // 2
                    new.append(piece // 2)
                    key = tuple(sorted(new))
                    if key not in seen:
                        seen.add(key)
                        nxt.append(key)
        frontier = nxt
        steps += 1


for trial in range(1, 33):
    assert oracle_value(trial)[1] == brute(trial), trial


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        n = int(tokens[position])
        position += 1
        bar, breaks = oracle_value(n)
        lines.append(f"{bar} {breaks}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "8 0\n8 3\n8 3\n"


def document(values):
    return f"{len(values)}\n" + "\n".join(str(value) for value in values) + "\n"


MAX_INPUT = document([LIMIT] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_INPUT = document([LIMIT - 1] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(OUTPUT_INPUT)

suite = Suite("LQDCANDY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 1, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([2 ** 59]),
    document([2 ** 59 - 1]),
    document([2 ** 59 + 1]),
])
suite.add_many("04_structured", [
    document([2 ** k for k in range(60)]),
    document([2 ** k - 1 for k in range(1, 60)]),
    document([LIMIT - 2 ** k for k in range(40)]),
    document([int("10" * 15, 2), int("01" * 15, 2), int("1100" * 7, 2)]),
    document([LIMIT // 2] * 64),
])
suite.add_many("05_adversarial", [
    document([LIMIT - 1 - 2 * index for index in range(20000)]),
    document([2 ** 59 - 1] * 1000),
    document([(LIMIT - 1) // 3] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(count)]), seeds=32, per_seed=200)


def exhaustive_blocks():
    for index in range(0, 200, 10):
        yield f"g{index:03d}", document(list(range(index + 1, index + 11)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases_max_value", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_cases_max_breaks", OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "2\n\n5\n\n7\n",
    "1\n\t5\t\n",
])
suite.add_many("11_state", [
    document([5, 5, 5, 5]),
    document([5, 8, 5, 8]),
    document([7, 5, 7, 5]),
])
suite.add_many("12_numeric", [
    document([LIMIT, LIMIT - 1, 2 ** 59, 2 ** 59 - 1, 5 * 10 ** 17]),
    document([999999999999999999, 1000000000000000000]),
    document([2 ** 59 + 2 ** 58, 2 ** 58 + 2 ** 57]),
])
suite.add("13_long_run", "max_cases_power", document([2 ** 59] * MAX_CASES))
suite.add("14_extreme", "combined_maxima", document(
    [LIMIT, LIMIT - 1, 2 ** 59, 2 ** 59 - 1, LIMIT - 2] * (MAX_CASES // 5)))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "crlf", "1\r\n5\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000000000000000005\n", raw=True)
suite.add("15_envelope", "two_values_one_line", "2\n5 7\n", raw=True)
suite.skip("16_recursion", "the splitting is a bit walk; the program never recurses and the statement allows no deep chain")
suite.skip("17_memory", "the program keeps a few 64-bit scalars; the statement gives no table, graph or string to allocate")
suite.skip("18_precision", "all values are integers up to 10^18 handled exactly in 64 bits; the statement has no fractional quantity")
suite.skip("19_collision", "the program uses no hash container or keyed lookup, only bit shifts and remainders")
suite.skip("20_heuristic_trap", "the answer is an exact bit formula with no greedy or heuristic choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
