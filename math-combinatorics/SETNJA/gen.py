#!/usr/bin/env python3
import random
import sys
from pathlib import Path

sys.set_int_max_str_digits(200000)

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "L*R\n"


def value(pattern):
    count = 1
    total = 1
    for char in pattern:
        if char == "L":
            total *= 2
        elif char == "R":
            total = total * 2 + count
        elif char == "*":
            total = total * 5 + count
            count *= 3
    return total


def oracle(text):
    tokens = text.split()
    pattern = tokens[0] if tokens else ""
    return f"{value(pattern)}\n"


assert oracle(SAMPLE) == "25\n"

MAX_INPUT = "R" * 10000 + "\n"
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = "*" * 10000 + "\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("SETNJA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "PPP\n",
    "LLL\n",
    "RRR\n",
    "***\n",
])
suite.add_many("03_boundary", [
    "L" * 9999 + "\n",
    "P" * 9999 + "\n",
])
suite.add_many("04_structured", [
    "LR" * 5000 + "\n",
    "RL" * 5000 + "\n",
    "P" * 5000 + "\n",
    "*P" * 5000 + "\n",
])
suite.add_many("05_adversarial", [
    "*" * 9999 + "\n",
    "*R" * 5000 + "\n",
    "P*" * 5000 + "\n",
])

suite.random_cases(lambda rng, count: (
    "".join(rng.choice("LLRRPP**") for _ in range(rng.randint(5, 300))) + "\n"),
    seeds=32, per_seed=20)


def exhaustive_items():
    alphabet = "LRP*"
    items = []
    for length in (1, 2):
        for number in range(len(alphabet) ** length):
            digits = []
            remaining = number
            for _ in range(length):
                digits.append(alphabet[remaining % 4])
                remaining //= 4
            items.append("".join(digits) + "\n")
    return items


def exhaustive_blocks():
    items = exhaustive_items()
    for index in range(0, len(items), 10):
        yield f"g{index:03d}", items[index:index + 10]


for label, block in exhaustive_blocks():
    for offset, item in enumerate(block):
        suite.add("07_exhaustive", f"{label}_{offset:03d}", item)

suite.add("08_max_input", "max_length", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_star", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " L*R\n",
    "L*R \n",
    "\n\nL*R\n\n",
])
suite.add_many("11_state", [
    "LRPL\n",
    "LRPL\r\n",
])
suite.add_many("12_numeric", [
    "L" * 10000 + "\n",
    "R" * 9999 + "P\n",
])
suite.add("13_long_run", "all_pause", "P" * 10000 + "\n")
suite.add("14_extreme", "max_then_jump", "*" * 9999 + "R\n")
suite.add_many("15_envelope", [
    "L*R\r\n",
    "\tL*R\t\n",
])
suite.add("15_envelope", "no_final_newline", "L*R", raw=True)
suite.add("18_precision", "long_carry_chain", "*R" * 4999 + "**\n")
suite.skip("16_recursion", "the solution is one iterative scan of the pattern, "
                           "so there is no recursion depth to exercise")
suite.skip("17_memory", "the largest state is two big integers of about 7000 "
                        "digits, a few kilobytes in total")
suite.skip("19_collision", "no hashing is used anywhere; the arithmetic is "
                           "exact big-integer addition and multiplication")
suite.skip("20_heuristic_trap", "the recurrence applies linearity exactly, so "
                                "there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
