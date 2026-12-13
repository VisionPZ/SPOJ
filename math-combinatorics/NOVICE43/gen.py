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

SAMPLE = "2\n2\n3\n"
MAX_N = 25
MAX_T = 100000


def bell_table(limit):
    stir = [[0] * (limit + 1) for _ in range(limit + 1)]
    stir[0][0] = 1
    for n in range(1, limit + 1):
        for k in range(1, n + 1):
            stir[n][k] = stir[n - 1][k - 1] + k * stir[n - 1][k]
    return [sum(stir[n][:n + 1]) for n in range(limit + 1)]


BELL = bell_table(MAX_N)


def brute(n):
    total = 0
    for word in itertools.product(range(n), repeat=n):
        seen = set()
        valid = True
        for value in word:
            if value > 0 and any(smaller not in seen for smaller in range(value)):
                valid = False
                break
            seen.add(value)
        if valid:
            total += 1
    return total


for length in range(1, 7):
    assert brute(length) == BELL[length], length


def answer(n):
    return BELL[n] if 0 <= n <= MAX_N else 0


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(str(answer(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n5\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{case}\n" for case in cases)


MAX_INPUT = document([11] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = f"{MAX_T}\n" + " ".join(["11"] * MAX_T) + "\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NOVICE43", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 1]),
    document([2, 2, 3]),
])
suite.add_many("03_boundary", [
    document([11]),
    document([10]),
    document([1, 11]),
    document([11, 1]),
])
suite.add_many("04_structured", [
    document(list(range(1, 12))),
    document(list(range(11, 0, -1))),
    document([11] * 10),
    document([1] * 10),
])
suite.add_many("05_adversarial", [
    document([1, 11] * 50),
    document([11, 1] * 50),
])
def random_block(rng, count):
    length = rng.randint(6, count)
    while True:
        values = [rng.randint(1, 11) for _ in range(length)]
        if len(set(values)) >= 3:
            return document(values)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 12))
    for index in range(0, len(values), 4):
        yield f"g{index:03d}", document(values[index:index + 4])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_max_spaced", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2  3 \n",
    "2\r\n2\r\n3\r\n",
    "2\n\n2\n\n3\n",
    "2\n0002\n0003\n",
])
suite.add_many("11_state", [
    document([2, 3, 2, 3]),
    document([11, 1, 11, 1]),
])
suite.add_many("12_numeric", [
    document([11, 11, 11]),
    document([11, 1, 11, 1, 11]),
])
suite.add("13_long_run", "five_thousand_max", document([11] * 5000))
suite.add("14_extreme", "max_with_min", document([11] * (MAX_T - 1) + [1]))
suite.add("15_envelope", "no_final_newline", "2\n2\n3", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t3\n")
suite.add("15_envelope", "trailing_spaces", "2\n2  \n3\t\n")
suite.skip("16_recursion", "N is at most 11 and the table is built iteratively")
suite.skip("17_memory", "the whole state is a 26 by 26 table of 64-bit counts")
suite.skip("18_precision", "all counts are exact integers below 2^63 in 64 bits")
suite.skip("19_collision", "no hashing, sorting or dictionary keys are used here")
suite.skip("20_heuristic_trap", "the Stirling recurrence is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
