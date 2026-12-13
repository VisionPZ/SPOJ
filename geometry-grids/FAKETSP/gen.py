#!/usr/bin/env python3
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """I started out at (0, 5).
Then I traveled to (3.7, 5).
After a couple of drinks I wobbled to (2.7, 4).
The next morning I woke up near (4, 3).
I finished my journey in (-.2, 8).
"""

SAMPLE_EXPECTED = """The salesman has traveled a total of 3.700 kilometers.
The salesman has traveled a total of 5.114 kilometers.
The salesman has traveled a total of 6.754 kilometers.
The salesman has traveled a total of 13.284 kilometers.
"""

NUMBER = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")


def points(line):
    found = []
    position = 0
    while True:
        opening = line.find("(", position)
        if opening < 0:
            break
        start = opening + 1
        while start < len(line) and line[start] in " \t":
            start += 1
        first = NUMBER.match(line, start)
        if not first:
            position = opening + 1
            continue
        after = first.end()
        while after < len(line) and line[after] in " \t":
            after += 1
        if after >= len(line) or line[after] != ",":
            position = opening + 1
            continue
        after += 1
        while after < len(line) and line[after] in " \t":
            after += 1
        second = NUMBER.match(line, after)
        if not second:
            position = opening + 1
            continue
        closing = second.end()
        while closing < len(line) and line[closing] in " \t":
            closing += 1
        if closing >= len(line) or line[closing] != ")":
            position = opening + 1
            continue
        found.append((float(first.group(0)), float(second.group(0))))
        position = closing + 1
    return found


def oracle(text):
    total = 0.0
    previous = None
    output = []
    for line in text.split("\n"):
        for x, y in points(line):
            if previous is not None:
                delta_x = x - previous[0]
                delta_y = y - previous[1]
                total += math.sqrt(delta_x * delta_x + delta_y * delta_y)
                output.append(
                    f"The salesman has traveled a total of {total:.3f} kilometers.")
            previous = (x, y)
    return "\n".join(output) + ("\n" if output else "")


assert oracle(SAMPLE) == SAMPLE_EXPECTED

for trial in range(200):
    generator = random.Random(9100 + trial)
    x = generator.uniform(-1000, 1000)
    y = generator.uniform(-1000, 1000)
    dx = generator.uniform(-100, 100)
    dy = generator.uniform(-100, 100)
    text = f"start ({x}, {y})\nnext ({x + dx}, {y + dy})\n"
    expected = oracle(text)
    distance = math.sqrt(dx * dx + dy * dy)
    assert expected == (f"The salesman has traveled a total of {distance:.3f} "
                        "kilometers.\n"), (text, expected)


def document(entries):
    return "".join(entry + "\n" for entry in entries)


def render(value, generator):
    kind = generator.randrange(6)
    if kind == 0:
        return str(int(value))
    if kind == 1:
        return f"{value:.1f}"
    if kind == 2:
        return f"{value:.3f}"
    if kind == 3:
        text = f"{value:.4f}"
        if text.startswith("0."):
            return text[1:]
        if text.startswith("-0."):
            return "-" + text[2:]
        return text
    if kind == 4:
        return f"{value:+.2f}"
    return f"{value:.6f}"


def random_document(generator, count):
    limit = generator.choice([3.0, 10.0, 1000.0, 1e6])
    entries = []
    for index in range(generator.randint(1, count)):
        x = generator.uniform(-limit, limit)
        y = generator.uniform(-limit, limit)
        entries.append(f"Stop {index} reached ({render(x, generator)}, "
                       f"{render(y, generator)}).")
    return document(entries)


generator = random.Random(20261213)

MAX_INPUT = document([
    f"Waypoint {index:05d} recorded at "
    f"({generator.uniform(-1e6, 1e6):.6f}, {generator.uniform(-1e6, 1e6):.6f})."
    for index in range(6000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

CORNERS = [(0.0, 0.0), (123456789.123, 987654321.456)]
MAX_OUTPUT = document([
    f"Corner {index:05d} at ({CORNERS[index % 2][0]:.3f}, "
    f"{CORNERS[index % 2][1]:.3f})."
    for index in range(7000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

walk_x = 0.0
walk_y = 0.0
LONG_RUN_ENTRIES = []
for index in range(4000):
    walk_x += generator.uniform(-1000, 1000)
    walk_y += generator.uniform(-1000, 1000)
    LONG_RUN_ENTRIES.append(f"Leg {index:04d} ended at ({walk_x:.3f}, {walk_y:.3f}).")
LONG_RUN = document(LONG_RUN_ENTRIES)

EXTREME = document([
    f"Extreme waypoint number {index:05d} reached at "
    f"({generator.uniform(-1e9, 1e9):.9f}, {generator.uniform(-1e9, 1e9):.9f}) "
    f"after a long detour around the coast."
    for index in range(2200)])

MEMORY = ("Long preamble " * 13000) + "(1, 2).\n(4, 6).\n"

BIG_INPUTS = [MAX_INPUT, MAX_OUTPUT, LONG_RUN, EXTREME, MEMORY]
assert len(MAX_INPUT.encode("ascii")) == max(len(text.encode("ascii")) for text in BIG_INPUTS)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == max(
    len(oracle(text).encode("ascii")) for text in BIG_INPUTS)

suite = Suite("FAKETSP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "I began at (0, 0).\n",
    "(2, 3)\n(2, 3)\n",
    "(0, 0)\n(3, 4)\n",
    "(-0, -0)\n(0, 0)\n",
])
suite.add_many("03_boundary", [
    document(["(0, 0)"] * 100),
    "(1e150, -1e150)\n(-1e150, 1e150)\n",
    "(1e-300, 0)\n(0, 1e-300)\n",
    "(-5, -5)\n(5, 5)\n(-5, 5)\n",
])
suite.add_many("04_structured", [
    document([f"({index}, {index * 2})" for index in range(200)]),
    document([f"({index}, {index * 2})" for index in range(199, -1, -1)]),
    document(["(7, 7)"] * 200),
    document(["(0, 0)" if index % 2 == 0 else "(100, 0)" for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document(["(0, 0)" if index % 2 == 0 else "(1000000, 1000000)"
              for index in range(1000)]),
    document(["(0.1, 0.2)"] * 5000),
    document([f"({index * 0.1}, {index * 0.1})" for index in range(2000)]),
])

suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    grid = [(x, y) for x in (-1.0, 0.0, 1.0) for y in (-1.0, 0.0, 1.0)]
    pairs = [f"({first[0]}, {first[1]}) then ({second[0]}, {second[1]})"
             for first in grid for second in grid]
    for index in range(0, len(pairs), 9):
        yield f"pairs{index:03d}", document(pairs[index:index + 9])
    small = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
    chains = [f"({a[0]}, {a[1]}) then ({b[0]}, {b[1]}) then ({c[0]}, {c[1]})"
              for a in small for b in small for c in small]
    for index in range(0, len(chains), 8):
        yield f"chains{index:03d}", document(chains[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "six_thousand_waypoints", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_thousand_corners", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  (0, 5)  \n(3, 7)\n",
    "(0,\t5)\n(1,\t2)\n",
    "(0,5)\n(3,4)\n",
    "( 0 , 5 )\n( 3 , 4 )\n",
    "(0, 5).\r\n(3, 7).\r\n",
    "From (0, 0) to (3, 4) then (6, 8).\n",
    "(see map) at (2, 2) and later (oops) at (5, 6).\n",
])
suite.add_many("11_state", [
    document(["(1, 2)", "(3, 4)", "(1, 2)", "(3, 4)", "(1, 2)", "(3, 4)"]),
    document(["(3, 4)", "(1, 2)", "(3, 4)", "(1, 2)", "(3, 4)", "(1, 2)"]),
])
suite.add_many("12_numeric", [
    "(1e150, 1e150)\n(-1e150, -1e150)\n",
    "(1e-300, 1e-300)\n(0, 0)\n",
    "(12345678901234567890, 0)\n(0, 0)\n",
    "(-0.0, -0.0)\n(0.0, 0.0)\n",
])
suite.add("13_long_run", "four_thousand_legs", LONG_RUN)
suite.add("14_extreme", "huge_coordinates_long_lines", EXTREME)
suite.add("15_envelope", "no_final_newline", "(0, 0)\n(3, 4)", raw=True)
suite.add_many("15_envelope", [
    "(0,\t0)\n(3,\t4)\n",
    "(0, 0)   \n(3, 4)   \n",
    "\n\n(0, 0)\n\n(3, 4)\n\n",
])
suite.add("17_memory", "one_long_line", MEMORY)
suite.add_many("18_precision", [
    document([f"({index}, {index})" for index in range(1000)]),
    document([f"({index * 0.001}, 0)" for index in range(1000)]),
    "(0.3333333333333333, 0.6666666666666666)\n(0.6666666666666666, 0.3333333333333333)\n",
])
suite.skip("16_recursion", "the input is scanned iteratively line by line, with no recursion")
suite.skip("19_collision", "no hashing or keyed containers are used, only streaming arithmetic")
suite.skip("20_heuristic_trap", "the route is given in order, so there is no choice a heuristic could make")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
