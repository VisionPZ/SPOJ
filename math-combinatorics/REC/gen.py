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

SAMPLE = "3\n1 1 1 10\n2 1 2 5\n5 2 20 30\n"
MAX_VALUE = 10 ** 100


def advance(a, b, n, m):
    if m == 1:
        return 0
    scale, shift = 1 % m, 0
    step_scale, step_shift = a % m, b % m
    while n > 0:
        if n & 1:
            scale, shift = (scale * step_scale % m,
                            (scale * step_shift + shift) % m)
        step_scale, step_shift = (step_scale * step_scale % m,
                                  (step_scale * step_shift + step_shift) % m)
        n >>= 1
    return (scale + shift) % m


def brute(a, b, n, m):
    value = 1 % m
    for _ in range(n):
        value = (a * value + b) % m
    return value


for trial in range(400):
    generator = random.Random(7300 + trial)
    a = generator.randint(0, 20)
    b = generator.randint(0, 20)
    n = generator.randint(0, 30)
    m = generator.randint(1, 30)
    assert advance(a, b, n, m) == brute(a, b, n, m), (a, b, n, m)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        a = int(tokens[position])
        b = int(tokens[position + 1])
        n = int(tokens[position + 2])
        m = int(tokens[position + 3])
        position += 4
        lines.append(str(advance(a, b, n, m)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n2\n7\n"


def document(cases):
    text = f"{len(cases)}\n"
    for a, b, n, m in cases:
        text += f"{a} {b} {n} {m}\n"
    return text


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(20000):
    MAX_CASES.append((
        generator.randint(10 ** 99, MAX_VALUE - 1),
        generator.randint(10 ** 99, MAX_VALUE - 1),
        generator.randint(10 ** 99, MAX_VALUE - 1),
        generator.randint(1, 100000),
    ))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([(0, 99999, 1, 100000)] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

LONG_RUN = document([(2, 3, MAX_VALUE, 99991)] * 20000)

suite = Suite("REC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0, 0, 1)]),
    document([(0, 0, 0, 2)]),
    document([(0, 0, 1, 7)]),
    document([(0, 5, 1, 7)]),
    document([(1, 0, 5, 10)]),
    document([(0, 0, MAX_VALUE, 100000)]),
])
suite.add_many("03_boundary", [
    document([(MAX_VALUE, MAX_VALUE, MAX_VALUE, 1)]),
    document([(MAX_VALUE, MAX_VALUE, MAX_VALUE, 100000)]),
    document([(MAX_VALUE, MAX_VALUE, 0, 100000)]),
    document([(0, 0, MAX_VALUE, 99999)]),
    document([(0, 0, 0, 100000)]),
    document([(1, 0, MAX_VALUE, 100000)]),
    document([(0, 1, MAX_VALUE, 100000)]),
    document([(MAX_VALUE, 0, 1, 99991)]),
])
suite.add_many("04_structured", [
    document([(1, 1, 5, 10)] * 50),
    document([(index, index, index, 100000) for index in range(1, 51)]),
    document([(index, index, index, 100000) for index in range(50, 0, -1)]),
    document([(7, 3, 11, 2 + index % 2) for index in range(40)]),
    document([(index % 5, index % 7, index, 1 + index % 6) for index in range(60)]),
])
suite.add_many("05_adversarial", [
    document([(1, 1, MAX_VALUE, 100000)]),
    document([(0, 7, MAX_VALUE, 100000)]),
    document([(2, 0, MAX_VALUE, 100000)]),
    document([(99999, 99999, MAX_VALUE, 100000)]),
    document([(99999, 1, MAX_VALUE - 1, 100000)]),
    document([(65536, 1, MAX_VALUE, 65536)]),
    document([(2, 1, MAX_VALUE, 2)]),
    document([(1, 99999, MAX_VALUE, 100000)]),
])


def pick(generator, high):
    mode = generator.randrange(4)
    if mode == 0:
        return generator.randint(0, 9)
    if mode == 1:
        return generator.randint(0, 1000)
    if mode == 2:
        return generator.randint(0, 10 ** 9)
    return generator.randint(0, high)


def random_block(generator, count):
    cases = []
    for _ in range(count):
        cases.append((pick(generator, MAX_VALUE),
                      pick(generator, MAX_VALUE),
                      pick(generator, MAX_VALUE),
                      generator.randint(1, 100000)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(a, b, n, m) for a in range(3) for b in range(3)
             for n in range(3) for m in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_big", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_five_digit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\n3\t1\t2\t3\n",
    "1\r\n3 1 2 3\r\n",
    "1\n3 1 2 3   \n",
    "1\n0003 0001 0002 0003\n",
])
suite.add_many("11_state", [
    document([(3, 5, 7, 11)] * 10),
    document([(2, 3, 10, 7), (2, 3, 10, 11)] * 5),
    document([(9, 4, 100, 13), (9, 4, 100, 17), (9, 4, 100, 13)]),
])
suite.add_many("12_numeric", [
    document([(MAX_VALUE, MAX_VALUE, MAX_VALUE, 99989)]),
    document([(99999, 99999, MAX_VALUE - 1, 99999)]),
    document([(99998, 99997, MAX_VALUE, 99991)]),
    document([(100000, 100000, 100000, 100000)]),
    document([(99999, 0, MAX_VALUE, 99999)]),
])
suite.add("13_long_run", "twenty_thousand_repeats", LONG_RUN)
suite.add("14_extreme", "all_maxima", document([
    (MAX_VALUE, MAX_VALUE, MAX_VALUE, 100000),
    (MAX_VALUE, MAX_VALUE, MAX_VALUE, 99991),
]))
suite.add("15_envelope", "no_final_newline", "1\n3 1 2 3", raw=True)
suite.add("15_envelope", "blank_tail", "1\n3 1 2 3\n\n\n")
suite.add("16_recursion", "huge_exponent", document([(2, 1, MAX_VALUE, 100000)]))
suite.add("17_memory", "many_cases",
          document([(index % 10, index % 7, index, 1 + index % 100000)
                    for index in range(20000)]))
suite.skip("18_precision",
           "the arithmetic is exact integer arithmetic below 2^63 with no floating point")
suite.add_many("19_collision", [
    document([(1, index, index, 100000) for index in range(200)]),
    document([(index % 2, index % 3, 1000 + index, 100000) for index in range(200)]),
])
suite.add_many("20_heuristic_trap", [
    document([(3, 2, 10, 4), (7, 3, 10, 6), (9, 2, 10, 12), (1, 5, 10, 10)]),
    document([(MAX_VALUE - 2, 7, MAX_VALUE, 100000)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
