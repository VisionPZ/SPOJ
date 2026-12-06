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

import numpy as np

MAX_COORD = 10 ** 9
MAX_QUALITY = 10000
COORD_BIAS = 1 << 31


def oracle_case(points):
    size = len(points)
    xs = np.array([point[0] for point in points], dtype=np.int64)
    ys = np.array([point[1] for point in points], dtype=np.int64)
    qualities = np.array([point[2] for point in points], dtype=np.int64)
    best = 0
    for anchor in range(size):
        delta_x = xs - xs[anchor]
        delta_y = ys - ys[anchor]
        divisor = np.gcd(np.abs(delta_x), np.abs(delta_y))
        divisor[anchor] = 1
        unit_x = delta_x // divisor
        unit_y = delta_y // divisor
        flip = (unit_x < 0) | ((unit_x == 0) & (unit_y < 0))
        unit_x[flip] = -unit_x[flip]
        unit_y[flip] = -unit_y[flip]
        keys = ((unit_x + COORD_BIAS) << 32) | (unit_y + COORD_BIAS)
        keys[anchor] = -1
        group_qualities = qualities.copy()
        group_qualities[anchor] = 0
        _, inverse = np.unique(keys, return_inverse=True)
        sums = np.bincount(inverse, weights=group_qualities).astype(np.int64)
        candidate = int(sums.max()) + int(qualities[anchor])
        if candidate > best:
            best = candidate
    return best


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        point_count = tokens[cursor]
        cursor += 1
        points = []
        for _ in range(point_count):
            points.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        answers.append(str(oracle_case(points)))
    return "\n".join(answers) + "\n"


SAMPLE = """5
4
0 0 1
1 1 1
2 2 1
3 3 1
5
0 0 -10
1 0 2
0 1 3
-1 0 2
0 -1 3
3
0 0 -1
1 1 -2
1 3 -5
2
0 0 666
1 7 -666
5
0 0 1
99999999 0 6
0 99999999 5
-99999999 0 6
0 -99999999 5
"""
SAMPLE_OUT = "4\n5\n0\n666\n13\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_case([(0, 0, 5)]) == 5
assert oracle_case([(0, 0, -5), (1, 1, -2)]) == 0
assert oracle_case([(0, 0, 3), (1, 0, 4), (2, 0, 5)]) == 12
assert oracle_case([(-1000000000, -1000000000, 10000),
                    (1000000000, 1000000000, 10000)]) == 20000


def render(cases):
    lines = [str(len(cases))]
    for points in cases:
        lines.append(str(len(points)))
        lines.extend(f"{x} {y} {quality}" for x, y, quality in points)
    return "\n".join(lines) + "\n"


def random_points(rng, count, bound=MAX_COORD):
    chosen = set()
    while len(chosen) < count:
        chosen.add((rng.randint(-bound, bound), rng.randint(-bound, bound)))
    return [(x, y, rng.randint(-MAX_QUALITY, MAX_QUALITY)) for x, y in sorted(chosen)]


def line_points(rng, count, quality):
    step_x = rng.choice([1, 2, -1, 3])
    step_y = rng.choice([0, 1, -1, 2])
    start_x = rng.randint(-MAX_COORD // 4, MAX_COORD // 4)
    start_y = rng.randint(-MAX_COORD // 4, MAX_COORD // 4)
    return [(start_x + index * step_x, start_y + index * step_y, quality)
            for index in range(count)]


def grid_points(rng, count):
    side = int(count ** 0.5)
    points = []
    for row in range(side):
        for column in range(side):
            if len(points) >= count:
                break
            points.append((row * 1000, column * 1000, rng.randint(-MAX_QUALITY, MAX_QUALITY)))
    return points


def random_block(rng, count):
    size = rng.choice([1, 2, 3, 5, 10, 20, 50, 120])
    cases = [random_points(rng, size, rng.choice([5, 1000, MAX_COORD])) for _ in range(count)]
    return render(cases)


def exhaustive_blocks():
    values = [-2, -1, 0, 1, 2]
    for first in values:
        for second in values:
            yield f"c{first + 2}{second + 2}", render([[(0, 0, first), (1, 0, second), (0, 1, 3)]])


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("ADAKOHL", oracle, ROOT, level=2,
              max_input_bytes=270000, max_output_bytes=800,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("single_positive", render([[(-1000000000, 1000000000, 10000)]])),
    ("single_negative", render([[(0, 0, -10000)]])),
    ("two_points", render([[(-1000000000, -1000000000, 10000),
                            (1000000000, 1000000000, -10000)]])),
    ("three_on_line", render([[(0, 0, 5), (2, 4, -3), (-3, -6, 7)]])),
    ("empty_line", render([[(0, 0, -1), (1, 5, -2), (-7, 3, -3)]])),
])

boundary_points = [
    (-MAX_COORD, -MAX_COORD, 10000),
    (MAX_COORD, MAX_COORD, 10000),
    (-MAX_COORD, MAX_COORD, -10000),
    (MAX_COORD, -MAX_COORD, 10000),
]
add_named("03_boundary", [
    ("corners", render([boundary_points])),
    ("max_quality", render([[(-MAX_COORD, 0, MAX_QUALITY), (0, 0, MAX_QUALITY),
                             (MAX_COORD, 0, MAX_QUALITY)]])),
    ("min_quality", render([[(-MAX_COORD, 0, -MAX_QUALITY), (0, 0, -MAX_QUALITY),
                             (MAX_COORD, 0, -MAX_QUALITY)]])),
    ("standard_limit", render([[(0, 0, 0), (1, 1, 0), (MAX_COORD, MAX_COORD, 0)]])),
])

structured_rng = random.Random(3101)
structured = [
    ("vertical", render([[(0, 0, 7), (0, 5, -2), (0, -9, 4)]])),
    ("horizontal", render([[(0, 0, -1), (5, 0, 6), (-9, 0, 3)]])),
    ("diagonal", render([[(0, 0, 2), (3, 3, 3), (-4, -4, 5)]])),
    ("grid", render([grid_points(structured_rng, 100)])),
    ("clustered", render([[(index % 10, index // 10, 1) for index in range(100)]])),
    ("all_negative", render([line_points(structured_rng, 500, -10000)])),
    ("all_positive", render([line_points(structured_rng, 500, 10000)])),
    ("counter_line", render([[(index, 0, 1) for index in range(400)] +
                            [(index * 7 + 3, 5, 10000) for index in range(60)]])),
]
add_named("04_structured", structured)

adversarial = []
for index in range(3):
    adversarial.append(render([line_points(random.Random(3200 + index), 3000, 10000)]))
adversarial.append(render([grid_points(random.Random(3299), 900)]))
adversarial.append(render([random_points(random.Random(3298), 3000)]))
add_named("05_adversarial", [(f"a{index:02d}", text) for index, text in enumerate(adversarial)])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(3300)
suite.add("08_max_input", "three_cases", render(
    [random_points(max_input_rng, 3000) for _ in range(3)]))

wide_output_cases = []
for case_number in range(100):
    wide_output_cases.append([(index, case_number * 1000, MAX_QUALITY) for index in range(300)])
suite.add("09_max_output", "hundred_cases", render(wide_output_cases))

format_cases = [
    ("crlf", SAMPLE.replace("\n", "\r\n")),
    ("tabs", SAMPLE.replace(" ", "\t")),
    ("spare_spaces", "\n".join("  " + line.replace(" ", "   ") + "  " for line in SAMPLE.split("\n"))),
    ("no_final_newline", SAMPLE.rstrip("\n")),
    ("blank_runs", "\n\n" + SAMPLE.replace("\n", "\n\n") + "\n\n"),
]
for label, text in format_cases:
    suite.add("10_format", label, text, raw=True)

repeat_rng = random.Random(3401)
repeat_line = line_points(repeat_rng, 50, 3)
suite.add("11_state", "repeated_same", render([repeat_line] * 30))
suite.add("11_state", "alternating", render([repeat_line if index % 2 == 0 else
                                            line_points(repeat_rng, 50, -3) for index in range(40)]))
suite.add("11_state", "growing", render([line_points(repeat_rng, 20 + 10 * index, 1)
                                        for index in range(30)]))

numeric_rng = random.Random(3501)
add_named("12_numeric", [
    ("max_sum", render([line_points(numeric_rng, 3000, MAX_QUALITY)])),
    ("min_sum", render([line_points(numeric_rng, 3000, -MAX_QUALITY)])),
    ("mixed_signs", render([[(index, 0, MAX_QUALITY if index % 2 == 0 else -MAX_QUALITY)
                             for index in range(1000)]])),
])

suite.add("13_long_run", "three_max_cases", render(
    [line_points(random.Random(3600 + index), 3000, 7) for index in range(3)]))
suite.add("14_extreme", "max_combined", render(
    [random_points(random.Random(3700 + index), 3000) for index in range(3)]))

suite.add("15_envelope", "no_newline", render([[(0, 0, 1), (1, 1, 2)]]).rstrip("\n"), raw=True)
suite.add("15_envelope", "cr_only", "1\r4\r-1000000000 -1000000000 10000\r0 0 1\r1000000000 1000000000 10000\r1 2 3\r", raw=True)
suite.add("15_envelope", "leading_zeros", "001\n003\n-000000001 000000000 0007\n000000000 000000001 -0002\n000000000 000000000 0005\n", raw=True)

suite.skip("16_recursion", "The statement asks for the best line through point pairs; the solution walks flat arrays and hash slots, so no legal input can force deep recursion.")
suite.add("17_memory", "hash_tables", render(
    [random_points(random.Random(3800 + index), 3000) for index in range(3)]))
suite.skip("18_precision", "Every coordinate difference, divisor and quality sum is an integer; the statement contains no floating-point value.")
suite.add("19_collision", "clustered_slopes", render([
    [(0, 0, 1)] + [(index, 1, 1) for index in range(1, 1500)] +
    [(index * 1000000000 // 1500, index * 1000000000 // 1500, -1) for index in range(1, 1500)]]))
suite.add("20_heuristic_trap", "long_thin_line", render([
    [(index, 0, 1) for index in range(20)] + [(index, index + 1, 5000) for index in range(3)]]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
