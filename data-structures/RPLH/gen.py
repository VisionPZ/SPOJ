#!/usr/bin/env python3
import math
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

GRAVITY = 9.806
PI = 2.0 * math.acos(0.0)
MAX_T = 100000

SAMPLE = "3\n10 10\n10 9\n8 9\n"


def angle(target, speed):
    ratio = target * GRAVITY / (speed * speed)
    if ratio > 1.0:
        return None
    return math.asin(ratio) * 180.0 / PI / 2.0


def line(index, target, speed):
    value = angle(target, speed)
    if value is None:
        return f"Scenario #{index}: -1"
    return f"Scenario #{index}: {value:.2f}"


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for index in range(1, count + 1):
        target = int(tokens[position])
        speed = int(tokens[position + 1])
        position += 2
        lines.append(line(index, target, speed))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == ("Scenario #1: 39.35\nScenario #2: -1\n"
                          "Scenario #3: 37.79\n")


def document(cases):
    text = f"{len(cases)}\n"
    for target, speed in cases:
        text += f"{target} {speed}\n"
    return text


MAX_INPUT = document([(9999, 9999)] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(10, 10)] * MAX_T)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RPLH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1 1\n",
    "1\n1 2\n",
    "2\n1 1\n1 2\n",
    "3\n1 1\n1 2\n1 3\n",
])
suite.add_many("03_boundary", [
    "1\n9999 9999\n",
    "1\n1 9999\n",
    "1\n9999 1\n",
    "2\n9999 9998\n9998 9999\n",
])
suite.add_many("04_structured", [
    "4\n10 10\n20 20\n30 30\n40 40\n",
    "4\n40 40\n30 30\n20 20\n10 10\n",
    "4\n100 100\n100 100\n100 100\n100 100\n",
    "6\n10 9\n10 10\n10 11\n10 12\n10 13\n10 14\n",
])
suite.add_many("05_adversarial", [
    "3\n1020 100\n1019 100\n98 10\n",
    "3\n9999 3150\n9999 3151\n3150 9999\n",
    "4\n1 9999\n2 9999\n3 9999\n4 9999\n",
    "2\n9999 9998\n9998 9998\n",
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 9999), rng.randint(1, 9999)) for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = [(a, b) for a in range(1, 6) for b in range(1, 6)]
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_valid", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n\n 10  10 \n",
    "2\n\t8\t9\t\n\t10\t10\n",
    "1\n0010 0100\n",
])
suite.add_many("11_state", [
    "3\n10 10\n10 10\n10 10\n",
    "3\n8 9\n10 10\n8 9\n",
])
suite.add_many("12_numeric", [
    "4\n1 9999\n9999 9999\n9999 1\n1 1\n",
    "2\n9999 3150\n3150 9999\n",
    "1\n5806 7541\n",
])
suite.add("13_long_run", "repeated", document([(1, 9999)] * MAX_T))
suite.add("14_extreme", "combined",
          document([(9999, 9999)] * (MAX_T // 2) + [(1, 1)] * (MAX_T // 2)))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "2\n1\t2\n3\t4\n",
    "2\r\n10 10\r\n8 9\r\n",
    "1\n10 10   \n",
])
suite.skip("16_recursion", "there is no recursion, only one loop over cases")
suite.skip("17_memory", "the whole state is a few doubles, no allocation")
suite.skip("19_collision", "no hashing or keyed container is used here")


def rounding_boundaries(limit):
    found = []
    for speed in range(1, 10000):
        center = round(speed * speed / GRAVITY)
        for target in range(max(1, center - 1500), min(9999, center) + 1):
            value = angle(target, speed)
            if value is None:
                continue
            scaled = value * 100.0
            half = abs(scaled - math.floor(scaled) - 0.5)
            exact = abs(scaled - round(scaled))
            if half < 1e-5 or exact < 1e-6:
                found.append((target, speed))
                if len(found) >= limit:
                    return found
    return found or [(10, 10), (8, 9)]


suite.add("18_precision", "rounding", document(rounding_boundaries(24)))
suite.add("18_precision", "chain",
          document([(target, 100) for target in range(1, 2001)]))
suite.add("20_heuristic_trap", "clamp", "2\n1020 100\n1021 100\n")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
