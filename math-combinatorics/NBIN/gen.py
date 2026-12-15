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

SAMPLE = "3\n1\n2\n3\n"
MAX_VALUE = 10 ** 15

FIB = [0, 1, 1]
while FIB[-1] <= MAX_VALUE:
    FIB.append(FIB[-1] + FIB[-2])


def answer(value):
    positions = []
    while value > 0:
        index = 2
        while index + 1 < len(FIB) and FIB[index + 1] <= value:
            index += 1
        positions.append(index - 2)
        value -= FIB[index]
    if not positions:
        return "0"
    length = positions[0] + 1
    return "".join("1" if (length - 1 - bit) in positions else "0"
                   for bit in range(length))


def brute(value):
    rank = 0
    candidate = 1
    while True:
        if candidate & (candidate >> 1) == 0:
            rank += 1
            if rank == value:
                return format(candidate, "b")
        candidate += 1


for trial in range(1, 301):
    assert answer(trial) == brute(trial), trial


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(answer(int(tokens[position])))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n10\n100\n"


def document(cases):
    text = f"{len(cases)}\n"
    for value in cases:
        text += f"{value}\n"
    return text


MAX_INPUT = document([MAX_VALUE] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([MAX_VALUE - 1] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("NBIN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([4]),
    document([1, 5]),
])
suite.add_many("03_boundary", [
    document([MAX_VALUE]),
    document([MAX_VALUE - 1]),
    document([FIB[73] - 1, FIB[73], FIB[73] + 1]),
    document([1, MAX_VALUE]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 100),
    document([1, 2] * 50),
    document([MAX_VALUE, 1] * 50),
])
suite.add_many("05_adversarial", [
    document([FIB[70] - 1, FIB[70], FIB[70] + 1]),
    document([FIB[60] - 1, FIB[60], FIB[60] + 1]),
    document([FIB[50] - 1, FIB[50], FIB[50] + 1]),
    document([2 ** 49 - 1, 2 ** 49, 2 ** 49 + 1]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_VALUE) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 301))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_near_max", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n3\r\n",
    "2\n3\t4\n",
    "\n\n2\n\n1\n\n2\n\n",
    "1\n0000000000000005\n",
])
suite.add_many("11_state", [
    document([5, 5, 5]),
    document([7, 3, 7, 3]),
    document([MAX_VALUE, MAX_VALUE, 1]),
])
suite.add_many("12_numeric", [
    document([MAX_VALUE, MAX_VALUE - 2]),
    document([MAX_VALUE - 1, MAX_VALUE]),
    document([2 ** 49, 2 ** 49 + 1]),
])
suite.add("13_long_run", "thousand_consecutive",
          document(list(range(MAX_VALUE - 999, MAX_VALUE + 1))))
suite.add("14_extreme", "combined_maxima",
          document([MAX_VALUE] * 500 + [MAX_VALUE - 1] * 500))
suite.add("15_envelope", "no_final_newline", "2\n1\n2", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\n")
suite.add("15_envelope", "trailing_spaces", "2\n1 \n2 \n")
suite.add("15_envelope", "crlf", "1\r\n4\r\n")
suite.skip("16_recursion",
           "no recursion: each query walks the Fibonacci table iteratively")
suite.skip("17_memory",
           "constant memory: a fixed Fibonacci table and one short output line")
suite.skip("18_precision",
           "all arithmetic is exact 64-bit integers, there is no rounding")
suite.skip("19_collision",
           "no hashing, maps or keyed structures are used anywhere")
suite.add_many("20_heuristic_trap", [
    document([3, 7, 11, 15, 23, 31]),
    document([2 ** 10 - 1, 2 ** 20 - 1, 2 ** 30 - 1]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
