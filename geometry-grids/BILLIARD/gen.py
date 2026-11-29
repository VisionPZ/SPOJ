#!/usr/bin/env python3
import cmath
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def oracle(input_text):
    values = [int(token) for token in input_text.split()]
    lines = []
    cursor = 0
    while cursor + 5 <= len(values):
        table_width, table_height, travel_seconds, vertical_bounces, horizontal_bounces = values[cursor:cursor + 5]
        cursor += 5
        if (table_width, table_height, travel_seconds, vertical_bounces, horizontal_bounces) == (0, 0, 0, 0, 0):
            break
        unfolded = complex(vertical_bounces * table_width, horizontal_bounces * table_height)
        angle_degrees = math.degrees(cmath.phase(unfolded))
        velocity = abs(unfolded) / travel_seconds
        lines.append("%.2f %.2f" % (angle_degrees, velocity))
    return "\n".join(lines) + ("\n" if lines else "")


SAMPLE_INPUT = "100 100 1 1 1\n200 100 5 3 4\n201 132 48 1900 156\n0 0 0 0 0\n"
SAMPLE_OUTPUT = "45.00 141.42\n33.69 144.22\n3.09 7967.81\n"

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("200 100 5 3 4\n0 0 0 0 0\n") == "33.69 144.22\n"
assert oracle("100 100 1 0 1\n0 0 0 0 0\n") == "90.00 100.00\n"
assert abs(math.degrees(math.atan2(400.0, 600.0)) - 33.690067525979785) < 1e-9


def write(name, cases):
    input_text = "".join("%d %d %d %d %d\n" % case for case in cases)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(oracle(input_text))


def build():
    write("2_edges", [
        (1, 1, 1, 0, 1), (1, 1, 1, 1, 0), (1, 10000, 1, 0, 1),
        (10000, 1, 1, 1, 0), (10000, 10000, 10000, 10000, 10000),
        (7, 11, 3, 1, 1), (9999, 9999, 9999, 9999, 9999),
        (0, 0, 0, 0, 0),
    ])
    write("3_wide", [
        (10000, 10000, 1, 10000, 10000),
        (10000, 10000, 10000, 1, 1),
        (1, 10000, 10000, 10000, 1),
        (10000, 1, 10000, 1, 10000),
    ])
    rng = random.Random(20261129)
    random_cases = []
    for _ in range(200):
        case = (rng.randint(1, 10000), rng.randint(1, 10000), rng.randint(1, 10000),
                rng.randint(0, 10000), rng.randint(0, 10000))
        if case[3] == 0 and case[4] == 0:
            continue
        random_cases.append(case)
    write("4_random", random_cases)
    io_cases = []
    for index in range(20000):
        io_cases.append((rng.randint(1, 10000), rng.randint(1, 10000), rng.randint(1, 10000),
                         rng.randint(0, 10000), rng.randint(0, 10000)))
    write("5_io", io_cases)
    print("generated %d random cases and %d IO cases" % (len(random_cases), len(io_cases)))


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)
build()
