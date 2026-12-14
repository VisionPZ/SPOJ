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

SAMPLE = "3 4\n12 16 67 43\n7 17 68 48\n14 15 77 54\n"
SAMPLE2 = "4 3\n10 20 30\n40 50 60\n70 80 90\n100 110 120\n"

ENCODE = 1024


def solve(rows):
    class_count = len(rows)
    events = [value * ENCODE + index
              for index, row in enumerate(rows)
              for value in row]
    events.sort()
    counts = [0] * class_count
    covered = 0
    best = None
    left = 0
    for right, code in enumerate(events):
        current = code & (ENCODE - 1)
        if counts[current] == 0:
            covered += 1
        counts[current] += 1
        while covered == class_count:
            difference = (events[right] >> 10) - (events[left] >> 10)
            if best is None or difference < best:
                best = difference
            dropped = events[left] & (ENCODE - 1)
            counts[dropped] -= 1
            if counts[dropped] == 0:
                covered -= 1
            left += 1
    return best


def brute(rows):
    best = None
    for choice in itertools.product(*rows):
        difference = max(choice) - min(choice)
        if best is None or difference < best:
            best = difference
    return best


for trial in range(300):
    generator = random.Random(7100 + trial)
    class_count = generator.randint(1, 3)
    student_count = generator.randint(1, 3)
    rows = [[generator.randint(0, 8) for _ in range(student_count)]
            for _ in range(class_count)]
    assert solve(rows) == brute(rows), rows


def oracle(text):
    tokens = text.split()
    class_count = int(tokens[0])
    student_count = int(tokens[1])
    rows = []
    position = 2
    for _ in range(class_count):
        rows.append([int(token) for token in tokens[position:position + student_count]])
        position += student_count
    return f"{solve(rows)}\n"


assert oracle(SAMPLE) == "2\n"
assert oracle(SAMPLE2) == "70\n"


def document(rows):
    student_count = len(rows[0])
    text = f"{len(rows)} {student_count}\n"
    for row in rows:
        text += " ".join(map(str, row)) + "\n"
    return text


MAX_ROWS = [[1000000000] * 1000 for _ in range(1000)]
MAX_INPUT = document(MAX_ROWS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

LONG_ROWS = [[123456789] * 1000 for _ in range(1000)]
LONG_INPUT = document(LONG_ROWS)
LONG_EXPECTED = oracle(LONG_INPUT)

EXTREME_ROWS = [[(row * 1000003 + column * 7919) % 1000000001
                 for column in range(1000)] for row in range(1000)]
EXTREME_INPUT = document(EXTREME_ROWS)
EXTREME_EXPECTED = oracle(EXTREME_INPUT)

MEMORY_ROWS = [[row * 1000 + column for column in range(1000)] for row in range(1000)]
MEMORY_INPUT = document(MEMORY_ROWS)
MEMORY_EXPECTED = oracle(MEMORY_INPUT)

MAX_OUTPUT = "3 2\n0 0\n1000000000 1000000000\n500000000 500000000\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1000000000\n"

suite = Suite("KOIREP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add_many("02_tiny", [
    "1 1\n5\n",
    "1 5\n3 8 1 9 2\n",
    "2 1\n7\n4\n",
    "2 2\n5 5\n5 5\n",
    "3 1\n1\n2\n3\n",
])
suite.add_many("03_boundary", [
    "1 1\n0\n",
    "1 1\n1000000000\n",
    "2 1\n0\n1000000000\n",
    "2 2\n0 1000000000\n1000000000 0\n",
    "3 3\n0 0 0\n1000000000 1000000000 1000000000\n500000000 500000000 500000000\n",
])
suite.add_many("04_structured", [
    document([list(range(10)) for _ in range(3)]),
    document([list(range(9, -1, -1)) for _ in range(3)]),
    document([[7] * 10 for _ in range(3)]),
    document([[5, 5, 6, 6, 7, 7] for _ in range(2)]),
    document([[index % 2 * 100 for index in range(10)] for _ in range(2)]),
])
suite.add_many("05_adversarial", [
    document([[index, 1000000000 - index] for index in range(1000)]),
    document([[index, index + 1000] for index in range(1000)]),
    document([[0] * 999 + [1000000000] for _ in range(1000)]),
    document([[index] for index in range(1000)]),
])


def random_block(rng, count):
    class_count = rng.randint(1, 6)
    student_count = rng.randint(1, 6)
    scale = rng.choice([1000, 1000000, 1000000000])
    rows = [[rng.randint(0, scale) for _ in range(student_count)]
            for _ in range(class_count)]
    return document(rows)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for class_count, student_count in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for values in itertools.product((1, 3), repeat=class_count * student_count):
            rows = [list(values[offset * student_count:(offset + 1) * student_count])
                    for offset in range(class_count)]
            yield f"g{index:03d}", document(rows)
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_grid", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_difference", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3  4 \n12 16 67 43\n7 17 68 48\n14 15 77 54 \n",
    "3\t4\n12\t16\t67\t43\n7\t17\t68\t48\n14\t15\t77\t54\n",
    "3 4\r\n12 16 67 43\r\n7 17 68 48\r\n14 15 77 54\r\n",
    "003 004\n0012 0016 0067 0043\n0007 0017 0068 0048\n0014 0015 0077 0054\n",
])
suite.add("10_format", "no_final_newline", "3 4\n12 16 67 43\n7 17 68 48\n14 15 77 54", raw=True)
suite.add_many("11_state", [
    "2 3\n1 2 3\n4 5 6\n",
    "2 3\n3 2 1\n6 5 4\n",
])
suite.add_many("12_numeric", [
    "2 1\n999999999\n1000000000\n",
    "2 2\n1000000000 999999999\n0 1\n",
    "4 1\n0\n1000000000\n0\n1000000000\n",
])
suite.add("13_long_run", "all_equal", LONG_INPUT, expected=LONG_EXPECTED)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "eof_no_newline", "1 2\n5 9", raw=True)
suite.add("15_envelope", "tabs_crlf", "2\t2\r\n1\t2\r\n3\t4\r\n")
suite.add("15_envelope", "leading_zeros", "02 02\n000 001\n002 003\n")
suite.add("15_envelope", "trailing_spaces", "2 2 \n1 2 \n3 4 \n")
suite.skip("16_recursion", "the sliding window is iterative with no recursion or call chain")
suite.add("17_memory", "largest_allocation", MEMORY_INPUT, expected=MEMORY_EXPECTED)
suite.add_many("18_precision", [
    "2 2\n999999998 1000000000\n999999997 999999999\n",
    "3 3\n0 1 2\n999999998 999999999 1000000000\n500000000 500000001 500000002\n",
    "2 3\n0 1000000000 500000000\n1000000000 0 500000000\n",
])
suite.skip("19_collision", "the algorithm sorts plain integers and never hashes a key")
suite.add_many("20_heuristic_trap", [
    "3 2\n0 10\n9 9\n11 11\n",
    "2 3\n0 100 101\n50 51 102\n",
    "4 3\n1 2 100\n3 4 101\n5 6 102\n7 8 103\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
