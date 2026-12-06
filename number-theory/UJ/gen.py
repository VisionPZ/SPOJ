#!/usr/bin/env python3
import os, random, sys

sys.set_int_max_str_digits(10000)

ROOT = os.path.dirname(os.path.abspath(__file__))

def oracle(n, d):
    return str(pow(n, d)) + "\n"

def write(name, cases):
    lines_in = []
    lines_out = []
    for n, d in cases:
        lines_in.append(f"{n} {d}")
        lines_out.append(oracle(n, d))
    lines_in.append("0 0")
    inp = "\n".join(lines_in) + "\n"
    out = "".join(lines_out)
    with open(os.path.join(ROOT, "in", f"{name}.txt"), "w") as f:
        f.write(inp)
    with open(os.path.join(ROOT, "out", f"{name}.out"), "w") as f:
        f.write(out)

random.seed(42)

SAMPLE = [(2, 2), (3, 4)]
SAMPLE_INP = "\n".join(f"{n} {d}" for n, d in SAMPLE) + "\n0 0\n"
SAMPLE_OUT = "".join(oracle(n, d) for n, d in SAMPLE)
with open(os.path.join(ROOT, "in", "1_sample.txt"), "w") as f:
    f.write(SAMPLE_INP)
with open(os.path.join(ROOT, "out", "1_sample.out"), "w") as f:
    f.write(SAMPLE_OUT)

write("2_edges", [
    (1, 0),
    (1, 1),
    (1, 2500),
    (1000, 0),
    (1000, 1),
])

write("3_wide", [
    (1000, 2500),
    (999, 2500),
    (1000, 2499),
])

write("4_random", [
    (random.randint(2, 1000), random.randint(1, 2500))
    for _ in range(50)
])

write("5_io", [
    (1000, 2500),
    (1000, 2500),
    (1000, 2500),
])