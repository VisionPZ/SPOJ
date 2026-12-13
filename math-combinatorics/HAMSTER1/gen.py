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

SAMPLE = "3\n10 10 0\n10 0 10\n10 10 10\n"


def solve(v0, k1, k2):
    angle = 0.5 * math.atan2(float(k1), -k2 / 4.0)
    points = v0 * v0 / 10.0 * (k2 / 4.0 + math.sqrt(k1 * k1 + k2 * k2 / 16.0))
    return angle, points


def line(v0, k1, k2):
    angle, points = solve(v0, k1, k2)
    return f"{angle:.3f} {points:.3f}"


def oracle(text):
    tokens = text.split()
    tests = int(tokens[0])
    position = 1
    lines = []
    for _ in range(tests):
        v0 = int(tokens[position])
        k1 = int(tokens[position + 1])
        k2 = int(tokens[position + 2])
        position += 3
        lines.append(line(v0, k1, k2))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0.785 100.000\n1.571 50.000\n0.908 128.078\n"


def document(cases):
    text = f"{len(cases)}\n"
    for v0, k1, k2 in cases:
        text += f"{v0} {k1} {k2}\n"
    return text


def case(v0, k1, k2):
    return [v0, k1, 1 if k1 + k2 == 0 else k2]


MAX_OUTPUT_INPUT = document([[100, 1000, 1000]] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)
MAX_INPUT = document([[100, 1000, 1000 - index % 2] for index in range(10000)])

suite = Suite("HAMSTER1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 0, 1]]),
    document([[1, 1, 0]]),
    document([[1, 1, 1]]),
    document([[100, 0, 1]]),
])
suite.add_many("03_boundary", [
    document([[1, 0, 1000]]),
    document([[1, 1000, 0]]),
    document([[100, 0, 1000]]),
    document([[100, 1000, 0]]),
    document([[100, 1, 2]]),
    document([[1, 1000, 1000]]),
])
suite.add_many("04_structured", [
    document([[10, 5, 5]] * 100),
    document([case(10, index % 10, (index * 3) % 11) for index in range(100)]),
    document([case(10, 10 - index % 10, index % 10) for index in range(1, 101)]),
    document([case(1 + index % 100, index % 1000, 1 + (index * 999) % 1000)
              for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document([case(10, 0, 1), case(10, 0, 1000), case(10, 1, 0), case(10, 1000, 0)]),
    document([case(1, 0, 1), case(100, 0, 1), case(1, 1, 0), case(100, 1, 0)]),
    document([case(10, 1, 1000), case(10, 1000, 1), case(10, 1, 999), case(10, 999, 1)]),
])


def random_block(rng, count):
    return document([case(rng.randint(1, 100), rng.randint(0, 1000), rng.randint(0, 1000))
                     for _ in range(rng.randint(1, count))])


suite.random_cases(random_block, seeds=32, per_seed=50)


def exhaustive_blocks():
    cases = [[v0, k1, k2] for v0 in (1, 10, 100)
             for k1 in range(0, 3) for k2 in range(0, 3) if k1 + k2 > 0]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_lines", MAX_INPUT)
suite.add("09_max_output", "max_points", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 10 10 0 \n",
    "1\n10  10   0\n",
    " 2 \n 10 10 0 \n 10 0 10 \n",
])
suite.add_many("11_state", [
    document([[10, 10, 10]] * 3),
    document([[10, 10, 10], [10, 0, 10], [10, 10, 0], [10, 10, 10]]),
])
suite.add_many("12_numeric", [
    document([[100, 1000, 1000]]),
    document([[100, 999, 1000]]),
    document([[100, 0, 999]]),
    document([[100, 1, 1]]),
    document([[1, 999, 1000]]),
])
suite.add("13_long_run", "ten_thousand_mixed", document(
    [case(1 + (index * 37) % 100, (index * 13) % 1001, 1 + (index * 7) % 1000)
     for index in range(10000)]))
suite.add("14_extreme", "combined_maxima", document(
    [case(100, 1000, 1000), case(100, 1000, 0), case(100, 0, 1000),
     case(1, 1000, 1000), case(100, 1, 1)] * 100))
suite.add("15_envelope", "no_final_newline", "1\n10 10 0", raw=True)
suite.add("15_envelope", "tabs", "1\n10\t10\t0\n")
suite.add("15_envelope", "trailing_spaces", "1\n10 10 0   \n")
suite.add("15_envelope", "crlf", "1\r\n10 10 0\r\n")
suite.skip("16_recursion", "the solution is a closed-form formula with no recursion or chain")
suite.skip("17_memory", "the program keeps three integers and a few doubles, a constant footprint")


def precision_document():
    scored = []
    for v0 in (1, 7, 10, 33, 99, 100):
        for k1 in range(0, 101):
            for k2 in range(0, 101):
                if k1 + k2 == 0:
                    continue
                angle, points = solve(v0, k1, k2)
                for value in (angle, points):
                    scored.append((abs(value * 1000 % 1 - 0.5), v0, k1, k2))
    scored.sort()
    chosen = []
    for _, v0, k1, k2 in scored:
        if (v0, k1, k2) not in chosen:
            chosen.append((v0, k1, k2))
        if len(chosen) == 12:
            break
    return document(chosen)


suite.add("18_precision", "rounding_edges", precision_document())
suite.skip("19_collision", "no hashing or keyed container is used, the output is pure arithmetic")
suite.add_many("20_heuristic_trap", [
    document([case(10, 0, 1000), case(10, 1000, 0), case(10, 1, 1000), case(10, 1000, 1)]),
    document([case(100, 1, 1000), case(100, 1000, 1), case(1, 1, 1000), case(1, 1000, 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
