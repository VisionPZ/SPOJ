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

GAME = 48 * 60
SAMPLE = "3\n1 01:10\n2 21:10\n2 31:30\n"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    events = []
    position = 1
    for _ in range(count):
        team = int(tokens[position])
        minutes, seconds = tokens[position + 1].split(":")
        events.append((int(minutes) * 60 + int(seconds), team))
        position += 2
    events.sort()
    goals = [0, 0, 0]
    lead = [0, 0, 0]
    leader = 0
    previous = 0
    for second, team in events:
        if leader:
            lead[leader] += second - previous
        previous = second
        goals[team] += 1
        if goals[1] > goals[2]:
            leader = 1
        elif goals[2] > goals[1]:
            leader = 2
        else:
            leader = 0
    if leader:
        lead[leader] += GAME - previous
    return (f"{lead[1] // 60:02d}:{lead[1] % 60:02d}\n"
            f"{lead[2] // 60:02d}:{lead[2] % 60:02d}\n")


def document(events):
    lines = [str(len(events))]
    for team, second in events:
        lines.append(f"{team} {second // 60:02d}:{second % 60:02d}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "20:00\n16:30\n"

MAX_INPUT = document([(1 + index % 2, index * 28) for index in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(2, 1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 804
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 12

suite = Suite("MIDO", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 5)]),
    document([(1, 2879)]),
    document([(2, 1), (1, 0)]),
    document([(1, 1), (2, 0)]),
])
suite.add_many("03_boundary", [
    document([(1, 1)]),
    document([(2, 2879)]),
    document([(1, 0), (2, 1)]),
    document([(2, 2878), (1, 2879)]),
    document([(2, 0), (1, 1)]),
    document([(1, 0), (2, 2879)]),
])
suite.add_many("04_structured", [
    document([(1 + index % 2, 60 * index) for index in range(10)]),
    document([(1, 10 * index) for index in range(20)]),
    document([(2, 10 * index) for index in range(20)]),
    document([(1 + index % 2, 2779 - 7 * index) for index in range(10)]),
    document([(1, 0), (1, 1), (2, 2), (2, 3), (1, 4), (1, 5), (2, 6), (2, 7)]),
])
suite.add_many("05_adversarial", [
    document([(1 + index % 2, index) for index in range(20)]),
    document([(1, 10), (2, 20), (2, 30)]),
    document([(1, 0), (2, 100), (1, 200), (2, 300), (1, 400), (2, 500)]),
    document([(2, 0), (1, 30), (2, 60), (1, 90), (2, 120), (1, 150)]),
    document([(1, 500), (2, 1000), (1, 1500), (2, 2000), (1, 2500), (2, 2800)]),
])


def random_block(rng, count):
    del count
    size = rng.randint(1, 100)
    seconds = sorted(rng.sample(range(GAME), size))
    return document([(rng.choice((1, 2)), second) for second in seconds])


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    cases = []
    for team in (1, 2):
        for second in (0, 30):
            cases.append([(team, second)])
    for first in (0, 30):
        for second in (0, 30):
            if first == second:
                continue
            for early in (1, 2):
                for late in (1, 2):
                    cases.append([(early, first), (late, second)])
    for index, events in enumerate(cases):
        yield f"g{index:03d}", document(events)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "alternating_full_range", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wire_to_wire", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  00:00 \n",
    "1\r\n1 00:00\r\n",
    "1\n1\t00:00\n",
    "1\n\n1 00:00\n",
    "1 \n1 00:00 ",
])
suite.add_many("11_state", [
    document([(1, 100), (2, 200)]),
    document([(2, 200), (1, 100)]),
    document([(2, 50), (1, 100), (2, 150)]),
    document([(1, 100), (2, 50), (2, 150)]),
])
suite.add_many("12_numeric", [
    document([(2, 59)]),
    document([(1, 59), (2, 119)]),
    document([(2, 0), (1, 59)]),
    document([(1, 2879), (2, 0)]),
])
suite.add_many("13_long_run", [
    document([(1, 10 * index) for index in range(100)]),
    document([(2, 11 * index) for index in range(100)]),
])
suite.add("14_extreme", "combined_maxima", document(
    [(1 + index % 2, second) for index, second in enumerate(
        [0, 2879] + [100 + 28 * step for step in range(98)])]))
suite.add("15_envelope", "no_final_newline", "2\n1 00:00\n2 00:01", raw=True)
suite.add_many("15_envelope", [
    "2\n1\t00:00\n2\t00:01\n",
    "2\r\n1 00:00\r\n2 00:01\r\n",
    "1\n1 00:59\n",
    "2\n  1   00:00 \n 2  01:00 \n",
])
suite.skip("16_recursion", "the whole computation is one iterative loop over at most 100 events")
suite.skip("17_memory", "the only storage is a fixed array of 100 events and 3 counters")
suite.skip("18_precision", "all arithmetic is exact integer seconds, far below any overflow")
suite.skip("19_collision", "no hashing or keyed container occurs anywhere in the algorithm")
suite.add_many("20_heuristic_trap", [
    document([(1, 7), (2, 20), (2, 30)]),
    document([(1, 0), (2, 1), (2, 2), (1, 3), (1, 4), (2, 5)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
