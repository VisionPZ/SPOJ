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

MAX_PARTICIPANTS = 9
MAX_VALUE = 100

PRIME = [True] * (MAX_VALUE * 2 + 1)
PRIME[0] = False
PRIME[1] = False
for candidate in range(2, int(len(PRIME) ** 0.5) + 1):
    if PRIME[candidate]:
        for multiple in range(candidate * candidate, len(PRIME), candidate):
            PRIME[multiple] = False


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        participant_count = int(tokens[cursor])
        cursor += 1
        names = tokens[cursor:cursor + participant_count]
        cursor += participant_count
        values = [int(token) for token in tokens[cursor:cursor + participant_count]]
        cursor += participant_count
        target = int(tokens[cursor])
        cursor += 1
        results = []
        for index, value in enumerate(values):
            if participant_count == 1:
                neighbor = 0
            elif index == participant_count - 1:
                neighbor = values[index - 1]
            else:
                neighbor = values[index + 1]
            computed = value + neighbor if PRIME[value] else value - neighbor
            results.append(abs(computed))
        qualifying = [index for index in range(participant_count)
                      if results[index] >= target]
        if qualifying:
            winner = min(qualifying, key=lambda index: results[index])
        else:
            winner = max(range(participant_count),
                         key=lambda index: results[index])
        answers.append(f"{names[winner]} {values[winner]}")
    return "\n".join(answers) + "\n"


def make_input(names, values, target):
    return f"{len(names)}\n{' '.join(names)}\n{' '.join(map(str, values))}\n{target}\n"


SAMPLE = "3\nJuan Pedro Maria\n58 31 76\n88\n"
SAMPLE_OUT = "Pedro 31\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\nSolo\n7\n7\n") == "Solo 7\n"
assert oracle("3\nA B C\n99 1 50\n99\n") == "A 99\n"
assert oracle("3\nA B C\n57 8 43\n50\n") == "C 43\n"
assert oracle("2\nA B\n4 9\n100\n") == "A 4\n"
assert PRIME[2] and PRIME[97] and not PRIME[1] and not PRIME[100]


def names_for(count, prefix="P"):
    return [f"{prefix}{index}" for index in range(count)]


def random_block(rng, item_count):
    participant_count = rng.randint(1, MAX_PARTICIPANTS)
    values = [rng.choice([rng.randint(0, MAX_VALUE), rng.randint(0, 20),
                          rng.choice([0, 1, 2, 3, 97, 98, 99, 100])])
              for _ in range(participant_count)]
    target = rng.choice([rng.randint(0, MAX_VALUE), rng.randint(0, 20),
                         rng.choice([0, 1, 50, 99, 100])])
    return make_input(names_for(participant_count), values, target)


def exhaustive_blocks():
    for value in range(13):
        for target in (0, 6, 12):
            yield f"v{value}t{target}", make_input(["Solo"], [value], target)
    for first in range(4):
        for second in range(4):
            yield f"p{first}{second}", make_input(["A", "B"], [first, second], 6)


def long_name(length, index):
    return ("Name" + str(index)).ljust(length, "x")[:length]


suite = Suite("G10186", oracle, ROOT, level=2,
              max_input_bytes=420, max_output_bytes=50)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    make_input(["Solo"], [100], 100),
    make_input(["A", "B"], [0, 0], 0),
    make_input(["A", "B"], [2, 3], 0),
    make_input(["A", "B", "C"], [2, 3, 5], 0),
])
suite.add_many("03_boundary", [
    make_input(names_for(9), [0] * 9, 0),
    make_input(names_for(9), [0] * 9, 100),
    make_input(names_for(9), [100] * 9, 100),
    make_input(names_for(9), [1] * 9, 0),
    make_input(names_for(9), [2] * 9, 100),
    make_input(names_for(9), [97, 98, 99, 100, 1, 2, 3, 4, 5], 99),
    make_input(["A", "B"], [100, 100], 100),
])
suite.add_many("04_structured", [
    make_input(names_for(9), [2, 3, 5, 7, 11, 13, 17, 19, 23], 20),
    make_input(names_for(9), [4, 6, 8, 9, 10, 12, 14, 15, 16], 10),
    make_input(names_for(9), [50] * 9, 50),
    make_input(names_for(9), [1, 2] * 4 + [1], 3),
    make_input(names_for(9), [2, 1] * 4 + [2], 3),
    make_input(names_for(9), list(range(1, 10)), 45),
    make_input(names_for(9), list(range(9, 0, -1)), 45),
])
suite.add_many("05_adversarial", [
    make_input(["A", "B", "C"], [99, 1, 98], 99),
    make_input(["A", "B", "C"], [100, 0, 99], 100),
    make_input(["A", "B", "C"], [4, 9, 4], 0),
    make_input(["A", "B", "C"], [1, 1, 1], 100),
    make_input(["A", "B", "C"], [2, 2, 2], 0),
    make_input(["A", "B", "C", "D"], [99, 100, 1, 2], 100),
    make_input(["A", "B"], [99, 1], 99),
    make_input(["A", "B"], [1, 99], 99),
])
suite.random_cases(random_block, seeds=32, per_seed=9)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "long_names", make_input(
    [long_name(30, index) for index in range(9)],
    [100, 97, 89, 83, 79, 73, 71, 67, 61], 100))
suite.add("09_max_output", "long_winner", make_input(
    [long_name(40, index) if index == 4 else f"N{index}" for index in range(9)],
    [97, 89, 83, 79, 100, 73, 71, 67, 61], 100))
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "3\n Juan  Pedro  Maria \n 58  31  76 \n 88 \n",
    "3\nJuan Pedro Maria\n0058 0031 0076\n0088\n",
    "3\nAna Luis Rosa\n10 20 30\n25",
    "3\nJuan\tPedro\tMaria\n58\t31\t76\n88\n",
])
suite.add_many("11_state", [
    make_input(names_for(9), [5] * 9, 5),
    make_input(names_for(9), [2, 3] * 4 + [2], 5),
    make_input(names_for(9), [99, 100] * 4 + [99], 100),
    make_input(names_for(9), [100, 99] * 4 + [100], 100),
])
suite.add_many("12_numeric", [
    make_input(["A", "B"], [100, 100], 0),
    make_input(["A", "B"], [100, 0], 100),
    make_input(["A", "B"], [0, 100], 100),
    make_input(names_for(9), [100] * 8 + [0], 200),
    make_input(names_for(9), [97] * 9, 194),
    make_input(names_for(9), [2] * 9, 4),
])
suite.add("13_long_run", "widest_case", make_input(
    [long_name(30, index) for index in range(9)],
    [99, 98, 97, 96, 95, 94, 93, 92, 91], 100))
suite.add("14_extreme", "combined", make_input(
    [long_name(40, index) for index in range(9)],
    [100] * 9, 200))
suite.add("15_envelope", "no_newline",
          "3\nJuan Pedro Maria\n58 31 76\n88", raw=True)
suite.add("15_envelope", "tabs",
          "2\nAnn\tBob\n7\t11\n9\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "2\nA B\n0007 0011\n0009\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "3\r\nJuan Pedro Maria\r\n58 31 76\r\n88", raw=True)
suite.skip("16_recursion", "The statement describes one flat line of participants; there is no recursive structure or deep chain to test.")
suite.add("17_memory", "max_case", make_input(
    [long_name(40, index) for index in range(9)],
    [100, 99, 98, 97, 96, 95, 94, 93, 92], 0))
suite.skip("18_precision", "All picks and results are integers from 0 to 200; the statement has no fractional values or rounding.")
suite.skip("19_collision", "The solution scans arrays of at most nine participants; the statement defines no hash container or keys.")
suite.add("20_heuristic_trap", "prefer_above_closer_below",
          make_input(["A", "B", "C"], [57, 8, 43], 50))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
