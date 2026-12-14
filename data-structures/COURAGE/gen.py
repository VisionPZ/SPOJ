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

SAMPLE = """10
6 5 12 48 3 20 4 2 3 7
6
COUNT 2 4
COUNT 7 9
GROW 12 4
COUNT 2 4
EAT 6 9
COUNT 7 9
"""


def document(values, events):
    lines = [str(len(values)), " ".join(map(str, values)), str(len(events))]
    lines.extend(events)
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    values = [int(tokens[position + offset]) for offset in range(count)]
    position += count
    size = 1
    while size < count:
        size *= 2
    infinity = 10 ** 30
    sums = [0] * (2 * size)
    minima = [infinity] * (2 * size)
    for index, value in enumerate(values):
        sums[size + index] = value
        minima[size + index] = value
    for node in range(size - 1, 0, -1):
        sums[node] = sums[2 * node] + sums[2 * node + 1]
        minima[node] = min(minima[2 * node], minima[2 * node + 1])
    event_count = int(tokens[position])
    position += 1
    output = []
    for _ in range(event_count):
        operation = tokens[position]
        first = int(tokens[position + 1])
        second = int(tokens[position + 2])
        position += 3
        if operation == "COUNT":
            left = first + size
            right = second + 1 + size
            total = 0
            lowest = infinity
            while left < right:
                if left & 1:
                    total += sums[left]
                    lowest = min(lowest, minima[left])
                    left += 1
                if right & 1:
                    right -= 1
                    total += sums[right]
                    lowest = min(lowest, minima[right])
                left >>= 1
                right >>= 1
            output.append(str(total - lowest))
        else:
            delta = -first if operation == "EAT" else first
            node = second + size
            sums[node] += delta
            minima[node] += delta
            node >>= 1
            while node:
                sums[node] = sums[2 * node] + sums[2 * node + 1]
                minima[node] = min(minima[2 * node], minima[2 * node + 1])
                node >>= 1
    return "\n".join(output) + ("\n" if output else "")


def brute(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    values = [int(tokens[position + offset]) for offset in range(count)]
    position += count
    event_count = int(tokens[position])
    position += 1
    output = []
    for _ in range(event_count):
        operation = tokens[position]
        first = int(tokens[position + 1])
        second = int(tokens[position + 2])
        position += 3
        if operation == "COUNT":
            segment = values[first:second + 1]
            output.append(str(sum(segment) - min(segment)))
        elif operation == "EAT":
            values[second] -= first
        else:
            values[second] += first
    return "\n".join(output) + ("\n" if output else "")


for trial in range(300):
    generator = random.Random(9000 + trial)
    count = generator.randint(1, 6)
    values = [generator.randint(-3, 5) for _ in range(count)]
    events = []
    for _ in range(generator.randint(1, 8)):
        choice = generator.random()
        if choice < 0.5:
            left = generator.randint(0, count - 1)
            right = generator.randint(left, count - 1)
            events.append(f"COUNT {left} {right}")
        else:
            amount = generator.randint(0, 4)
            index = generator.randint(0, count - 1)
            events.append(f"{'EAT' if choice < 0.75 else 'GROW'} {amount} {index}")
    case = document(values, events)
    assert oracle(case) == brute(case), case

assert oracle(SAMPLE) == "60\n10\n63\n5\n"

MAX_VALUES = [10 ** 9] * 100000
max_events = []
for index in range(100000):
    if index % 2 == 0:
        max_events.append("EAT 1000000000 99999")
    else:
        max_events.append("GROW 1000000000 99999")
MAX_INPUT = document(MAX_VALUES, max_events)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(MAX_VALUES, ["COUNT 0 99999"] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)


def random_document(rng, events):
    count = rng.randint(1, 25)
    values = [rng.randint(0, 10 ** 9) for _ in range(count)]
    lines = []
    for _ in range(events):
        choice = rng.random()
        if choice < 0.5:
            left = rng.randint(0, count - 1)
            right = rng.randint(left, count - 1)
            lines.append(f"COUNT {left} {right}")
        else:
            amount = rng.randint(0, 10 ** 6)
            index = rng.randint(0, count - 1)
            lines.append(f"{'EAT' if choice < 0.75 else 'GROW'} {amount} {index}")
    return document(values, lines)


def exhaustive_blocks():
    cases = []
    for value in range(3):
        cases.append(document([value], ["COUNT 0 0"]))
        cases.append(document([value], ["EAT 1 0", "COUNT 0 0"]))
    for first in range(3):
        for second in range(3):
            cases.append(document([first, second], ["COUNT 0 1"]))
            cases.append(document([first, second], ["COUNT 0 0", "COUNT 1 1"]))
            cases.append(document([first, second], ["GROW 2 0", "COUNT 0 1"]))
    for values in ([0, 1, 2], [2, 1, 0], [1, 1, 1]):
        for query in ("COUNT 0 2", "COUNT 0 1", "COUNT 1 2"):
            cases.append(document(values, [query]))
    for index, case in enumerate(cases):
        yield f"e{index:03d}", case


suite = Suite("COURAGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([10], ["COUNT 0 0"]),
    document([7], ["COUNT 0 0", "EAT 3 0", "COUNT 0 0"]),
    document([3, 8], ["COUNT 0 1", "COUNT 0 0", "COUNT 1 1"]),
    document([5, 5], ["COUNT 0 1"]),
])
suite.add_many("03_boundary", [
    document([10 ** 9], ["COUNT 0 0"]),
    document([0], ["GROW 1000000000 0", "COUNT 0 0"]),
    document([0] * 100000, ["COUNT 0 99999"]),
    document([10 ** 9] * 100000, ["COUNT 0 99999"]),
])
suite.add_many("04_structured", [
    document(list(range(1000)), ["COUNT 0 999", "COUNT 250 749", "COUNT 999 999"]),
    document(list(range(999, -1, -1)), ["COUNT 0 999", "COUNT 0 0", "COUNT 500 500"]),
    document([42] * 1000, ["COUNT 0 999", "EAT 50 500", "COUNT 0 999"]),
    document([index % 7 for index in range(1000)], ["COUNT 0 999", "COUNT 100 900"]),
    document([10 ** 9 if index % 2 else 0 for index in range(1000)],
             ["COUNT 0 999", "COUNT 0 1", "COUNT 1 2"]),
])
suite.add_many("05_adversarial", [
    document([10 ** 9] * 100000,
             ["COUNT 1 99998", "EAT 1000000000 50000", "COUNT 1 99998",
              "GROW 1000000000 50000", "COUNT 0 99999"]),
    document(list(range(100000)),
             ["COUNT 0 99999", "COUNT 1 99998", "COUNT 2 99999", "COUNT 0 99997"]),
    document([1] * 100000, ["COUNT 0 99999"] * 3 + ["EAT 1 0", "COUNT 0 99999"]),
])
suite.random_cases(random_document, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_events", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_range_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 \n 6  5 12 48 3 20 4 2 3 7 \n 6 \n COUNT 2 4 \nCOUNT 7 9\nGROW 12 4\n"
    "COUNT 2 4\nEAT 6 9\nCOUNT 7 9\n",
    "10\r\n6 5 12 48 3 20 4 2 3 7\r\n6\r\nCOUNT 2 4\r\nCOUNT 7 9\r\nGROW 12 4\r\n"
    "COUNT 2 4\r\nEAT 6 9\r\nCOUNT 7 9\r\n",
    "10\n\t6\t5\t12\t48\t3\t20\t4\t2\t3\t7\n6\nCOUNT\t2\t4\nCOUNT 7 9\nGROW 12 4\n"
    "COUNT 2 4\nEAT 6 9\nCOUNT 7 9\n",
    "10\n\n6 5 12 48 3 20 4 2 3 7\n\n6\nCOUNT 2 4\nCOUNT 7 9\nGROW 12 4\n"
    "COUNT 2 4\nEAT 6 9\nCOUNT 7 9\n",
])
suite.add_many("11_state", [
    document([5], ["COUNT 0 0", "GROW 5 0", "COUNT 0 0", "EAT 5 0", "COUNT 0 0"]),
    document([1, 2, 3], ["COUNT 0 2", "EAT 1 0", "COUNT 0 2", "GROW 1 0", "COUNT 0 2"]),
    document([2, 2, 2], ["COUNT 0 2", "GROW 3 1", "COUNT 0 2", "EAT 3 1", "COUNT 0 2"]),
])
suite.add_many("12_numeric", [
    document([10 ** 9] * 100000, ["COUNT 0 99999", "EAT 1000000000 0", "COUNT 0 99999"]),
    document([10 ** 9], ["COUNT 0 0", "EAT 2000000000 0", "COUNT 0 0",
                         "GROW 4000000000 0", "COUNT 0 0"]),
    document([0, 10 ** 9], ["EAT 1 0", "COUNT 0 1"]),
])
long_values = [(index * 7919) % (10 ** 9) for index in range(100000)]
long_events = []
for index in range(100000):
    position = (index * 104729) % 100000
    if index % 3 == 0:
        other = (position * 31) % 100000
        long_events.append(f"COUNT {min(position, other)} {max(position, other)}")
    elif index % 3 == 1:
        long_events.append(f"EAT 1 {position}")
    else:
        long_events.append(f"GROW 1 {position}")
suite.add("13_long_run", "hundred_thousand_events", document(long_values, long_events))
extreme_events = []
for index in range(100000):
    if index % 4 == 0:
        extreme_events.append("EAT 1000000000 0")
    elif index % 4 == 1:
        extreme_events.append("COUNT 0 99999")
    elif index % 4 == 2:
        extreme_events.append("GROW 1000000000 0")
    else:
        extreme_events.append("COUNT 1 99998")
suite.add("14_extreme", "combined_maxima",
          document([10 ** 9] * 100000, extreme_events))
suite.add("15_envelope", "no_final_newline",
          "2\n3 1\n2\nCOUNT 0 1\nGROW 5 0", raw=True)
suite.add_many("15_envelope", [
    "3\n4 9 2  \n2\nCOUNT 0 2   \nEAT 3 1 \n",
    "3\r\n4\t9\t2\r\n2\r\nCOUNT\t0\t2\r\nGROW 1 2\r\n",
    "003\n004 009 002\n002\nCOUNT 000 002\nEAT 003 001\n",
    "2\n+3 +1\n1\nCOUNT +0 +1\n",
])
suite.add_many("20_heuristic_trap", [
    document([4, 1, 7, 1, 4],
             ["COUNT 0 4", "COUNT 0 1", "COUNT 1 3", "COUNT 2 2", "GROW 9 0", "COUNT 0 4"]),
    document([100, 1, 50, 1, 100], ["COUNT 0 4", "EAT 99 0", "COUNT 0 4"]),
])
suite.skip("16_recursion", "segment tree recursion depth is logarithmic, at most 17 frames")
suite.skip("17_memory", "the segment tree needs about 6.4 MB, far below the 1536 MB limit")
suite.skip("18_precision", "all values and sums are exact 64-bit integers, no floating point")
suite.skip("19_collision", "no hashing is used, only array indices and integer comparisons")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
