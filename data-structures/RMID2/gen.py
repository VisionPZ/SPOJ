#!/usr/bin/env python3
import heapq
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

SAMPLE = "1\n9\n10\n2\n5\n1\n18\n-1\n-1\n4\n3\n-1\n8\n7\n-1\n0\n"


def run_case(sequence):
    lower = []
    upper = []
    lines = []
    for value in sequence:
        if value == 0:
            break
        if value == -1:
            lines.append(-lower[0])
            heapq.heappop(lower)
            if len(upper) > len(lower):
                heapq.heappush(lower, -heapq.heappop(upper))
        else:
            if not lower or value <= -lower[0]:
                heapq.heappush(lower, -value)
            else:
                heapq.heappush(upper, value)
            if len(lower) > len(upper) + 1:
                heapq.heappush(upper, -heapq.heappop(lower))
            elif len(upper) > len(lower):
                heapq.heappush(lower, -heapq.heappop(upper))
    return lines


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    lines = []
    for _ in range(case_count):
        sequence = []
        while tokens[position] != 0:
            sequence.append(tokens[position])
            position += 1
        position += 1
        lines.extend(run_case(sequence))
    return "\n".join(str(line) for line in lines) + "\n"


assert oracle(SAMPLE) == "5\n9\n3\n7\n"


def document(cases):
    text = f"{len(cases)}\n"
    for sequence in cases:
        text += "".join(f"{value}\n" for value in sequence) + "0\n"
    return text


def random_case(rng, adds):
    sequence = []
    for _ in range(adds):
        sequence.append(rng.randint(1, 1000000000))
        if rng.random() < 0.3:
            sequence.append(-1)
    while sequence and sequence[-1] != -1 and rng.random() < 0.5:
        sequence.append(-1)
    return sequence


def block_case(seed, blocks, per_block):
    rng = random.Random(seed)
    sequence = []
    for _ in range(blocks):
        for _ in range(per_block):
            sequence.append(rng.randint(1, 1000000000))
        for _ in range(per_block):
            sequence.append(-1)
    return sequence


MAX_INPUT = document([block_case(1, 1000, 100), block_case(2, 1000, 100), block_case(3, 1000, 100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
NEAR_INPUT = document([block_case(4, 999, 100), block_case(5, 999, 100), block_case(6, 999, 100)])
NEAR_EXPECTED = oracle(NEAR_INPUT)

suite = Suite("RMID2", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, -1]]),
    document([[2, 1, -1]]),
    document([[5, 4, -1]]),
    document([[1, 2, 3, -1, -1, -1]]),
])
suite.add_many("03_boundary", [
    document([[1000000000, -1]]),
    document([[1000000000, 1000000000, -1]]),
    document([[1, 2, -1]]),
    document([[1, 1, 1, -1, -1, -1]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101)) + [-1] * 100]),
    document([list(range(100, 0, -1)) + [-1] * 100]),
    document([[7] * 100 + [-1] * 100]),
    document([[1, -1, 2, -1, 3, -1, 4, -1]]),
])
suite.add_many("05_adversarial", [
    document([[5, 1, 9, 3, 7, -1, -1, -1, -1, -1]]),
    document([[1, 2, 3, 4, 5, 6, -1, -1, -1]]),
    document([[4, 4, 4, 4, -1, -1]]),
])
suite.random_cases(lambda rng, count: document(
    [random_case(rng, rng.randint(1, 60)) for _ in range(rng.randint(1, 3))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    sequences = []
    for first in range(1, 4):
        for second in range(1, 4):
            for third in range(1, 4):
                for queries in range(1, 3):
                    sequences.append([first, second, third] + [-1] * queries)
    for index in range(0, len(sequences), 10):
        yield f"g{index:03d}", document(sequences[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_block_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_cases", NEAR_INPUT, expected=NEAR_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 9 \n -1 \n 0 \n",
    "1\r\n9\r\n-1\r\n0\r\n",
])
suite.add_many("11_state", [
    document([[3, 1, 2, -1, -1], [3, 1, 2, -1, -1]]),
    document([[3, 1, 2, -1, -1], [2, 1, 3, -1, -1]]),
])
suite.add("12_numeric", "max_values", document(
    [[1000000000, 999999999, 1000000000, -1, -1, -1]]))
suite.add("13_long_run", "equal_run", document([[42] * 100000 + [-1] * 100000]))
suite.add("14_extreme", "combined_maxima", document([block_case(7, 1000, 100)]))
suite.add("15_envelope", "no_final_newline", "1\n5\n3\n-1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\n5\t3\n-1\n0\n")
suite.add("15_envelope", "leading_zeros", "01\n0005\n003\n-1\n0\n")
suite.skip("16_recursion", "the input is a flat sequence with no nested structure")
suite.skip("17_memory", "two heaps hold at most 100000 integers together")
suite.add("18_precision", "int_boundary_values", document(
    [[2147483647, 1000000000, 1, -1, -1, -1]]))
suite.skip("19_collision", "the solution uses heaps and comparisons, never hashing")
suite.add("20_heuristic_trap", "middle_of_insertion_order", document(
    [[10, 1, 9, 2, 8, 3, -1, -1, -1]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
