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

SAMPLE = "1\n2\n3\n4\n-1\n-1\n5\n6\n7\n-1\n0\n\n2\n3\n-1\n0\n"


def run_case(sequence):
    lower = []
    upper = []
    lines = []
    for value in sequence:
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
    lines = []
    sequence = []
    for token in tokens:
        if token == 0:
            lines.extend(str(line) for line in run_case(sequence))
            lines.append("")
            sequence = []
        else:
            sequence.append(token)
    lines.extend(str(line) for line in run_case(sequence))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n3\n5\n\n2\n\n"


def document(cases):
    return "\n".join("".join(f"{value}\n" for value in sequence) + "0\n"
                     for sequence in cases)


def max_sequence(seed, inserts=100000, queries=100000):
    generator = random.Random(seed)
    values = sorted(generator.randint(1, 2147483647) for _ in range(inserts))
    return values + [-1] * queries


MAX_CASES = [max_sequence(seed) for seed in (11, 12, 13)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
NEAR_CASES = [max_sequence(seed, queries=99999) for seed in (21, 22, 23)]
NEAR_INPUT = document(NEAR_CASES)
NEAR_EXPECTED = oracle(NEAR_INPUT)

suite = Suite("RMID", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[2, -1]]),
    document([[1, 1, -1]]),
    document([[1, 2, -1]]),
    document([[5, -1, 6, -1]]),
    document([[1, 2, 3, -1, -1, -1]]),
])
suite.add_many("03_boundary", [
    document([[1, -1]]),
    document([[1, 2147483647, -1]]),
    document([[2147483647] * 3 + [-1] * 3]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001)) + [-1] * 1000]),
    document([[7] * 1000 + [-1] * 1000]),
    document([[index // 100 + 1 for index in range(1000)] + [-1] * 500]),
    document([[1] * 500 + [2] * 500 + [-1] * 4]),
])
suite.add_many("05_adversarial", [
    document([[1, -1, 1, -1, 1, -1, 1, -1]]),
    document([[2] * 4 + [-1] * 4]),
    document([[1] * 3 + [-1] * 3]),
    document([[1, -1]] * 100),
])


def random_sequence(generator, inserts):
    sequence = []
    live = 0
    value = generator.randint(1, 1000)
    for _ in range(inserts):
        value = min(2147483647, value + generator.randint(0, 5000000))
        sequence.append(value)
        live += 1
        if generator.random() < 0.35:
            sequence.append(-1)
            live -= 1
    for _ in range(generator.randint(0, live)):
        sequence.append(-1)
    return sequence


suite.random_cases(lambda generator, count: document(
    [random_sequence(generator, generator.randint(1, count))
     for _ in range(generator.randint(1, 3))]),
    seeds=32, per_seed=30)


def exhaustive_sequences(limit=4):
    results = []
    sequence = []

    def walk(last, live):
        results.append(tuple(sequence))
        if len(sequence) == limit:
            return
        for value in (1, 2, 3):
            if value >= last:
                sequence.append(value)
                walk(value, live + 1)
                sequence.pop()
        if live > 0:
            sequence.append(-1)
            walk(last, live - 1)
            sequence.pop()

    walk(1, 0)
    return results


def exhaustive_blocks():
    sequences = exhaustive_sequences(4)
    for index in range(0, len(sequences), 10):
        block = [list(sequence) for sequence in sequences[index:index + 10]]
        yield f"g{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_cases", NEAR_INPUT, expected=NEAR_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2 \n -1 \n 0 \n\n 3 \n -1 \n 0 \n",
    "1\r\n2\r\n-1\r\n0\r\n\r\n3\r\n-1\r\n0\r\n",
])
suite.add_many("11_state", [
    document([[1, 2, -1], [1, 2, -1]]),
    document([[4, 5, -1], [1, 2, -1]]),
    document([[7, -1, 7, -1]]),
])
suite.add("12_numeric", "int_max", document([[2147483647, -1]]))
suite.add("12_numeric", "int_span", document([[1, 2147483647, -1, -1]]))
suite.add("13_long_run", "equal_run", document([[42] * 100000 + [-1] * 100000]))
suite.add("14_extreme", "combined_maxima",
          document([[2147483647] * 100000 + [-1] * 100000]))
suite.add("15_envelope", "no_final_newline", "1\n2\n-1\n0", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t-1\n0\n", raw=True)
suite.add("15_envelope", "leading_zeros", "0001\n0002\n-1\n0\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n2\r\n-1\r\n0\r\n", raw=True)
suite.add("15_envelope", "spare_spaces", " 1 \n 2 \n -1 \n 0 \n", raw=True)
suite.skip("16_recursion", "the input is a flat token stream with no recursive structure")
suite.skip("17_memory", "two heaps hold at most 100000 integers together")
suite.add("18_precision", "int_boundary",
          document([[2147483646, 2147483647, -1, -1]]))
suite.skip("19_collision", "the solution uses heaps and comparisons, never hashing")
suite.add("20_heuristic_trap", "smaller_middle", document([[1, 1, 2, 2, -1, -1]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
