#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "0101\n10000\n00\n"


def greedy(bits):
    operations = 0
    parity = 0
    for bit in bits:
        if (int(bit) ^ parity) == 1:
            operations += 1
            parity ^= 1
    return operations


def brute(bits):
    start = bits
    goal = "0" * len(bits)
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        state, distance = pending.popleft()
        if state == goal:
            return distance
        for index in range(len(state)):
            following = list(state)
            for position in range(index, len(state)):
                following[position] = "1" if following[position] == "0" else "0"
            following = "".join(following)
            if following not in seen:
                seen.add(following)
                pending.append((following, distance + 1))
    return -1


for length in range(1, 9):
    for bits in ("".join(item) for item in itertools.product("01", repeat=length)):
        assert greedy(bits) == brute(bits), bits


def document(lines):
    return "".join(line + "\n" for line in lines)


def oracle(text):
    lines = []
    for index, token in enumerate(text.split(), start=1):
        lines.append(f"Game #{index}: {greedy(token)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Game #1: 3\nGame #2: 2\nGame #3: 0\n"

generator = random.Random(20261219)
MAX_INPUT = document(["".join(generator.choice("01") for _ in range(1000))
                      for _ in range(2000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["1" + "01" * 499 + "0"] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PEBBLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    "1\n",
    "00\n",
    "111\n",
])
suite.add_many("03_boundary", [
    "0" * 1000 + "\n",
    "1" * 1000 + "\n",
    "1" + "0" * 999 + "\n",
    "01" * 500 + "\n",
])
suite.add_many("04_structured", [
    "00001111\n",
    "11110000\n",
    "10101010\n",
    "01010101\n",
    "11001100\n",
])
suite.add_many("05_adversarial", [
    "1" + "01" * 499 + "0\n",
    "01" * 499 + "00\n",
    "1" * 500 + "0" * 500 + "\n",
])
suite.random_cases(lambda rng, count: document(
    ["".join(rng.choice("01") for _ in range(rng.randint(1, 50)))
     for _ in range(count)]), seeds=32, per_seed=20)


def exhaustive_blocks():
    lines = ["".join(item) for length in range(1, 11)
             for item in itertools.product("01", repeat=length)]
    yield "length_1_to_10", document(lines)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 0101 \n",
    "0101\r\n10000\r\n",
    "\n\n0101\n\n",
])
suite.add_many("11_state", [
    "0101\n0101\n",
    "0101\n10000\n",
    "10000\n0101\n",
])
suite.add_many("12_numeric", [
    "1" * 1000 + "\n" + "0" * 1000 + "\n",
    "1" * 999 + "0\n",
])
suite.add("13_long_run", "many_alternating", document(["1100" * 250] * 2000))
suite.add("14_extreme", "max_length_max_ops", document(["1" + "01" * 499 + "0"] * 1999 + ["0"]))
suite.add("15_envelope", "no_final_newline", "0101", raw=True)
suite.add("15_envelope", "leading_zeros", "000001\n000000\n")
suite.add("15_envelope", "blank_lines", "\n101\n\n010\n\n")
suite.skip("16_recursion", "the scan is a single loop, so no recursion depth exists")
suite.skip("17_memory", "one 4096-byte token buffer is the whole state, independent of n")
suite.skip("18_precision", "everything is bit parity, with no floating point arithmetic")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the leftmost 1 forces each operation, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
