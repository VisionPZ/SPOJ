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

SAMPLE = "5\n0 1 3 0 2\n4\n1 1 3 0\n3\n1 2 3\n-1\n"


def winnable(values):
    higher = 0
    for index in range(len(values) - 1, -1, -1):
        if values[index] > index + 1:
            return False
        total = values[index] + higher
        if total % (index + 1) != 0:
            return False
        higher += total // (index + 1)
    return True


def brute(values):
    start = tuple(values)
    seen = {start}
    pending = [start]
    while pending:
        state = pending.pop()
        if all(value == 0 for value in state):
            return True
        for index in range(len(state)):
            if state[index] == index + 1:
                following = list(state)
                following[index] = 0
                for lower in range(index):
                    following[lower] += 1
                following = tuple(following)
                if following not in seen:
                    seen.add(following)
                    pending.append(following)
    return False


for size in range(1, 5):
    for values in itertools.product(range(0, 4), repeat=size):
        if all(value == 0 for value in values):
            continue
        assert winnable(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    answers = []
    position = 0
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == -1:
            break
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        answers.append("S" if winnable(values) else "N")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "N\nS\nN\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "-1\n"


def chain_case(size):
    values = [0] * size
    higher = 0
    for index in range(size, 0, -1):
        remainder = higher % index
        stone = (index - remainder) % index
        if stone == 0 and index > 1:
            stone = index
        values[index - 1] = stone
        higher += (stone + higher) // index
    return values


DEEP_CHAIN = chain_case(500)
assert winnable(DEEP_CHAIN)

MAX_CASE = [500] * 500
MAX_CASES = [MAX_CASE] * 1024
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([[1]] * 1024)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TAP2012A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[500]]),
    document([[1, 1]]),
    document([[0, 2]]),
    document([[1, 0]]),
    document([[0, 0, 3]]),
    document([[0, 0, 0, 4]]),
])
suite.add_many("03_boundary", [
    document([[0] * 499 + [500]]),
    document([[0] * 499 + [499]]),
    document([[1] + [0] * 499]),
    document([list(range(1, 501))]),
    document([list(range(0, 500))]),
    document([[0] * 250 + [250] + [0] * 249]),
    document([[500] + [0] * 498 + [0]]),
])
suite.add_many("04_structured", [
    document([list(range(500, 0, -1))]),
    document([[index % 3 for index in range(500)]]),
    document([[index % 2 for index in range(500)]]),
    document([[7] * 500]),
    document([[index % 7 + 1 for index in range(500)]]),
    document([[min(index, 500 - index) for index in range(500)]]),
])
suite.add_many("05_adversarial", [
    document([[1, 1, 3, 0]]),
    document([[0, 0, 2, 4]]),
    document([[1, 2, 2, 4]]),
    document([[0, 4]]),
    document([[0, 0, 6, 0]]),
    document([[2, 0, 0]]),
    document([DEEP_CHAIN]),
])

def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 80)
        values = [rng.randint(0, index) if rng.random() < 0.6 else rng.randint(0, 500)
                  for index in range(1, size + 1)]
        if all(value == 0 for value in values):
            values[rng.randrange(size)] = rng.randint(1, 500)
        cases.append(values)
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for size in range(1, 4):
        for values in itertools.product(range(0, 3), repeat=size):
            if all(value == 0 for value in values):
                continue
            cases.append(list(values))
    for size in (4,):
        for values in itertools.product(range(0, 2), repeat=size):
            if all(value == 0 for value in values):
                continue
            cases.append(list(values))
    for start in range(0, len(cases), 13):
        yield f"g{start:03d}", document(cases[start:start + 13])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximal_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 0 1 3 0 2 \n 4 \n 1 1 3 0 \n 3 \n 1 2 3 \n -1 \n",
    "5\r\n0 1 3 0 2\r\n4\r\n1 1 3 0\r\n3\r\n1 2 3\r\n-1\r\n",
    "5\n0\t1\t3\t0\t2\n4\n1\t1\t3\t0\n3\n1\t2\t3\n-1\n",
    "\n5\n\n0 1 3 0 2\n\n-1\n\n",
    "1\n1\n-1 \n",
])
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("11_state", [
    document([[1, 1, 3, 0], [1, 1, 3, 0]]),
    document([[1, 1, 3, 0], [0, 3, 1, 1]]),
    document([[0, 2], [2, 0]]),
    document([[1], [1], [1], [1]]),
])
suite.add_many("12_numeric", [
    document([[500] * 500]),
    document([[500] * 250 + [0] * 250]),
    document([[0] * 499 + [500], [500] + [0] * 499]),
    document([[1, 2, 3, 4, 5], [5, 4, 3, 2, 1]]),
])
suite.add("13_long_run", "half_max_cases_run", document(MAX_CASES[:512]))
suite.add("14_extreme", "combined_maxima", document(
    [[500 if index % 2 else index + 1 for index in range(500)],
     [index + 1 if index % 2 else 500 for index in range(500)],
     DEEP_CHAIN,
     [500] * 500]))
suite.add("15_envelope", "tabs_short", "5\t0\t1\t3\t0\t2\n-1\n")
suite.add("15_envelope", "eof_without_terminator", "4\n1 1 3 0\n")
suite.add("15_envelope", "leading_zeros", "05\n001 03 0 2 0\n-1\n")
suite.add("20_heuristic_trap", "largest_first_greedy_fails", document(
    [[0, 2, 2, 4], [1, 0, 2, 4], [1, 2, 0, 0], [0, 1, 3, 0]]))
suite.add("20_heuristic_trap", "counts_only_fails", document(
    [[0, 3, 3, 0], [0, 2, 6, 0], [0, 4, 2, 4]]))
suite.skip("16_recursion", "the greedy scan is a flat loop over at most 500 boxes")
suite.skip("17_memory", "only a 501-element array and a few counters are allocated")
suite.skip("18_precision", "the move counter stays below the 250000-stone total in 64 bits")
suite.skip("19_collision", "no hashing or keyed containers appear in the greedy scan")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
