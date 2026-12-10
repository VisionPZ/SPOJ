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

MAX_SEGMENTS = 100000


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    cursor = 1
    blue = []
    for _ in range(count):
        blue.append((float(tokens[cursor]), float(tokens[cursor + 1]),
                     float(tokens[cursor + 2])))
        cursor += 3
    red = []
    for _ in range(count):
        red.append((float(tokens[cursor]), float(tokens[cursor + 1]),
                    float(tokens[cursor + 2])))
        cursor += 3
    return blue, red


def oracle(text):
    blue, red = parse(text)
    answer = 0
    for first_x, second_x, level in blue:
        low_x = min(first_x, second_x)
        high_x = max(first_x, second_x)
        for first_y, second_y, position_x in red:
            if low_x <= position_x <= high_x and \
                    min(first_y, second_y) <= level <= max(first_y, second_y):
                answer += 1
    return str(answer) + "\n"


SAMPLE = """3
0.36295 0.557494 0.184032
0.0479258 0.214097 0.508344
0.234284 0.969098 0.739363
0.499323 0.739797 0.138495
0.829265 0.22551 0.290582
0.791082 0.069214 0.450979
"""
SAMPLE_OUT = "4\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n0.1 0.3 0.2\n0.2 0.4 0.3\n") == "1\n"
assert oracle("1\n0.1 0.3 0.2\n0.5 0.7 0.2\n") == "0\n"
assert oracle("2\n0.1 0.9 0.5\n0.2 0.8 0.5\n0.2 0.8 0.5\n0.1 0.9 0.5\n") == "4\n"


def format_input(blue, red):
    lines = [str(len(blue))]
    lines.extend(f"{first:.6f} {second:.6f} {level:.6f}"
                 for first, second, level in blue)
    lines.extend(f"{first:.6f} {second:.6f} {position:.6f}"
                 for first, second, position in red)
    return "\n".join(lines) + "\n"


def identical_case(count, first_x, second_x, level, position_x, first_y, second_y):
    blue = [(first_x, second_x, level)] * count
    red = [(first_y, second_y, position_x)] * count
    return format_input(blue, red), count * count


def random_block(rng, item_count):
    blue = []
    red = []
    for _ in range(item_count):
        blue.append((rng.random(), rng.random(), rng.random()))
        red.append((rng.random(), rng.random(), rng.random()))
    return format_input(blue, red)


def exhaustive_blocks():
    blue_shapes = [(x1, x2, y)
                   for x1 in (0.0, 1.0) for x2 in (0.0, 1.0) for y in (0.0, 1.0)]
    red_shapes = [(y1, y2, x)
                  for y1 in (0.0, 1.0) for y2 in (0.0, 1.0) for x in (0.0, 1.0)]
    for blue_index, blue in enumerate(blue_shapes):
        for red_index, red in enumerate(red_shapes):
            yield f"b{blue_index}r{red_index}", format_input([blue], [red])


suite = Suite("CS345A1", oracle, ROOT, level=2,
              max_input_bytes=5500000, max_output_bytes=12)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    format_input([(0.0, 1.0, 0.5)], [(0.0, 1.0, 0.5)]),
    format_input([(0.0, 1.0, 0.5)], [(0.0, 0.4, 0.5)]),
    format_input([(0.2, 0.3, 0.5)], [(0.0, 1.0, 0.5)]),
    format_input([(0.5, 0.5, 0.5)], [(0.5, 0.5, 0.5)]),
    format_input([(0.5, 0.5, 0.5)], [(0.5, 0.5, 0.4)]),
    format_input([(0.0, 1.0, 0.0)], [(0.3, 0.7, 0.5)]),
    format_input([(0.0, 1.0, 1.0)], [(0.3, 0.7, 0.5)]),
])
suite.add_many("03_boundary", [
    format_input([(0.0, 1.0, 0.5)] * 1000, [(0.0, 1.0, 0.5)] * 1000),
    format_input([(0.0, 0.0, 0.5)] * 1000, [(0.5, 0.5, 0.0)] * 1000),
    format_input([(0.0, 1.0, 0.0)] * 1000, [(0.0, 0.0, 0.5)] * 1000),
    format_input([(0.0, 1.0, 1.0)] * 1000, [(1.0, 1.0, 0.5)] * 1000),
    format_input([(0.0, 1.0, 0.000001)] * 1000, [(0.000001, 0.000001, 0.5)] * 1000),
])
suite.add_many("04_structured", [
    format_input([(0.0, 1.0, index / 100.0) for index in range(100)],
                 [(0.0, 1.0, 0.5)] * 100),
    format_input([(0.0, 1.0, 0.5)] * 100,
                 [(0.0, 1.0, index / 100.0) for index in range(100)]),
    format_input([(0.0, 1.0, 0.5)] * 100, [(0.0, 1.0, 0.5)] * 100),
    format_input([(0.0, 0.5, 0.5)] * 100, [(0.0, 1.0, 0.5)] * 100),
    format_input([(0.5, 1.0, 0.5)] * 100, [(0.0, 1.0, 0.5)] * 100),
    format_input([(0.0, 1.0, 0.25)] * 100, [(0.25, 0.75, 0.5)] * 100),
])
suite.add_many("05_adversarial", [
    format_input([(0.0, 1.0, 0.5)] * 2000, [(0.0, 1.0, 0.5)] * 2000),
    format_input([(0.0, 0.0, 0.5)] * 2000, [(0.0, 1.0, 0.0)] * 2000),
    format_input([(0.0, 1.0, 0.0)] * 2000, [(0.0, 0.0, 0.5)] * 2000),
    format_input([(0.0, 1.0, 0.5)] * 2000,
                 [(index / 2000.0, index / 2000.0, 0.5) for index in range(2000)]),
])
suite.random_cases(random_block, seeds=32, per_seed=150)
suite.exhaustive_cases(exhaustive_blocks)
large_blue = [(0.0, 1.0, 0.5)] * MAX_SEGMENTS
large_red = [(0.0, 1.0, 0.5)] * MAX_SEGMENTS
suite.add("08_max_input", "all_intersect",
          identical_case(MAX_SEGMENTS, 0.0, 1.0, 0.25, 0.5, 0.0, 1.0)[0],
          expected=str(MAX_SEGMENTS * MAX_SEGMENTS) + "\n")
suite.add("09_max_output", "full_count",
          identical_case(MAX_SEGMENTS, 0.0, 1.0, 0.5, 0.5, 0.0, 1.0)[0],
          expected=str(MAX_SEGMENTS * MAX_SEGMENTS) + "\n")
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "3\n 0.36295  0.557494  0.184032 \n 0.0479258  0.214097  0.508344 \n 0.234284  0.969098  0.739363 \n 0.499323  0.739797  0.138495 \n 0.829265  0.22551  0.290582 \n 0.791082  0.069214  0.450979 \n",
    "3\n0.362950 0.557494 0.184032\n0.0479258 0.214097 0.508344\n0.234284 0.969098 0.739363\n0.499323 0.739797 0.138495\n0.829265 0.225510 0.290582\n0.791082 0.069214 0.450979\n",
])
suite.add_many("11_state", [
    format_input([(0.0, 1.0, 0.5)] * 500, [(0.0, 1.0, 0.5)] * 500),
    format_input([(0.0, 0.5, 0.5), (0.5, 1.0, 0.5)] * 250,
                 [(0.0, 1.0, 0.5), (0.0, 1.0, 0.75)] * 250),
    format_input([(index / 500.0, 1.0 - index / 500.0, 0.5) for index in range(500)],
                 [(0.0, 1.0, index / 500.0) for index in range(500)]),
])
suite.add_many("12_numeric", [
    format_input([(0.0, 1.0, 0.5)] * 300, [(0.0, 1.0, 0.0)] * 300),
    format_input([(0.0, 1.0, 0.0)] * 300, [(0.0, 1.0, 0.0)] * 300),
    format_input([(0.0, 1.0, 1.0)] * 300, [(1.0, 1.0, 0.5)] * 300),
    format_input([(0.0, 0.0, 0.0)] * 300, [(0.0, 0.0, 0.0)] * 300),
])
suite.add("13_long_run", "all_intersect_variant",
          identical_case(MAX_SEGMENTS, 0.25, 0.75, 0.5, 0.5, 0.25, 0.75)[0],
          expected=str(MAX_SEGMENTS * MAX_SEGMENTS) + "\n")
suite.add("14_extreme", "combined_max",
          identical_case(MAX_SEGMENTS, 0.0, 1.0, 0.0, 1.0, 0.0, 1.0)[0],
          expected=str(MAX_SEGMENTS * MAX_SEGMENTS) + "\n")
suite.add("15_envelope", "no_newline",
          "1\n0.0 1.0 0.5\n0.0 1.0 0.5", raw=True)
suite.add("15_envelope", "tabs",
          "1\n0.0\t1.0\t0.5\n0.0\t1.0\t0.5\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "1\n00.0 01.0 00.5\n00.0 01.0 00.5\n", raw=True)
suite.add("15_envelope", "crlf_no_final",
          "1\r\n0.0 1.0 0.5\r\n0.0 1.0 0.5", raw=True)
suite.skip("16_recursion", "The sweep is an iterative event loop; the statement defines no recursive structure or deep chain.")
suite.add("17_memory", "max_events",
          identical_case(MAX_SEGMENTS, 0.0, 1.0, 0.75, 0.25, 0.0, 1.0)[0],
          expected=str(MAX_SEGMENTS * MAX_SEGMENTS) + "\n")
suite.add("18_precision", "touching_decimal",
          format_input([(0.123456, 0.654321, 0.333333)],
                       [(0.111111, 0.555555, 0.333333)]))
suite.add("18_precision", "scientific_notation",
          "3\n1.5e-05 5.0e-05 2.5e-5\n0.00001 1E-4 0.5\n2.5e-05 1.0e+00 9.99e-05\n"
          "1.0e-05 3.0e-05 2.5e-05\n0.0 1.0 0.00005\n9.99e-05 0.5 0.5\n", raw=True)
suite.add("18_precision", "scientific_mixed_touch",
          "2\n0.0000123 0.5 5e-05\n1e-06 2e-06 1e-05\n"
          "0.00005 0.2 1.23e-05\n1.0E-5 2.0E-5 1.5e-6\n", raw=True)
suite.skip("19_collision", "Coordinates are sorted floats and counted in a Fenwick tree; the statement defines no hash container or keys.")
suite.add("20_heuristic_trap", "strict_inside_misses_touch",
          format_input([(0.1, 0.3, 0.2)], [(0.2, 0.4, 0.3)]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
