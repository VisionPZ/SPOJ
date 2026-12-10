#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    cursor = 1
    answers = []
    for _ in range(case_count):
        height = tokens[cursor]
        cursor += 1
        total = height * (height + 1) // 2
        ans = total // 3
        answers.append(str(ans))
    return "\n".join(answers) + "\n"


SAMPLE = """1
3
"""
SAMPLE_OUT = """2
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1\n") == "0\n"
assert oracle("1\n2\n") == "1\n"
assert oracle("1\n4\n") == "3\n"
assert oracle("1\n5\n") == "5\n"
assert oracle("1\n6\n") == "7\n"
assert oracle("1\n0\n") == "0\n"
assert oracle("1\n7\n") == "9\n"
assert oracle("1\n100\n") == "1683\n"
# Verify some known values
assert oracle("10\n1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n") == "0\n1\n2\n3\n5\n7\n9\n12\n15\n18\n"


def write(name, heights):
    input_text = str(len(heights)) + "\n" + "\n".join(str(h) for h in heights) + "\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def build():
    rng = random.Random(20261202)
    # Edge cases: minimum, small values
    write("2_edges", [0, 1, 2, 3, 9999999999])
    # Wide cases: spread over range
    write("3_wide", [1000000000, 5000000000, 9999999999])
    # Random cases
    random_cases = [rng.randint(0, 9999999999) for _ in range(80)]
    write("4_random", random_cases)
    # IO stress: many small cases
    io_cases = [rng.randint(0, 10000000) for _ in range(200000)]
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", [3])
build()