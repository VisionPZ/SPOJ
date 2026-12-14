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

SAMPLE = "2\n1.0 1.0 2.0 0.5\n1.0 1.0 0.5 2.0\n"


def formula(points):
    best = 0.0
    for mask in range(16):
        high = None
        low = None
        for point in points:
            total = 0.0
            for axis in range(4):
                value = point[axis]
                if (mask >> axis) & 1:
                    total += value
                else:
                    total -= value
            if high is None or total > high:
                high = total
            if low is None or total < low:
                low = total
        candidate = high - low
        if candidate > best:
            best = candidate
    return best


def brute(points):
    best = 0.0
    for first in points:
        for second in points:
            best = max(best, sum(abs(first[axis] - second[axis]) for axis in range(4)))
    return best


for trial in range(200):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 5)
    pool = [0, 1, -1, 2, 0.5, -0.5, 0.25, 2.5]
    points = [tuple(generator.choice(pool) for _ in range(4)) for _ in range(count)]
    assert abs(formula(points) - brute(points)) < 1e-9, points


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    points = []
    position = 1
    for _ in range(count):
        points.append(tuple(float(tokens[position + axis]) for axis in range(4)))
        position += 4
    return f"{formula(points):.3f}\n"


assert oracle(SAMPLE) == "3.000\n"


def number(value):
    if isinstance(value, str):
        return value
    if isinstance(value, int):
        return str(value)
    return repr(value)


def document(points):
    text = f"{len(points)}\n"
    for point in points:
        text += " ".join(number(value) for value in point) + "\n"
    return text


generator = random.Random(20261214)
MAX_POINTS = [[generator.randint(-1000000000, 1000000000) for _ in range(4)]
              for _ in range(100000)]
MAX_INPUT = document(MAX_POINTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_POINTS = [[-1000000000] * 4 if index % 2 == 0 else [1000000000] * 4
                    for index in range(100000)]
MAX_OUTPUT = document(MAX_OUTPUT_POINTS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ICAMPSEQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0, 0, 0, 0]]),
    document([[5, 5, 5, 5], [5, 5, 5, 5]]),
    document([[0.5, 0.5, 0.5, 0.5], [-0.5, -0.5, -0.5, -0.5]]),
    document([[-3, 4, -5, 6]]),
])
suite.add_many("03_boundary", [
    document([[-1000000000, -1000000000, -1000000000, -1000000000]]),
    document([[1000000000, 1000000000, 1000000000, 1000000000],
              [-1000000000, -1000000000, -1000000000, -1000000000]]),
    document([[999999999, -1000000000, 0, 1], [-999999999, 1000000000, 0, -1]]),
])
suite.add_many("04_structured", [
    document([[index, index * 2, index * 3, index * 4] for index in range(1000)]),
    document([[index * 4, index * 3, index * 2, index] for index in range(1000)]),
    document([[7, 7, 7, 7] for _ in range(1000)]),
    document([[index % 2, index % 3, -(index % 5), index % 7] for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([[0, 0, 0, 0], [5, 5, 5, 5], [10, 0, 0, 0]]),
    document([[1000000000, 0, 0, 0], [-1000000000, 0, 0, 0],
              [0, 1000000000, 0, 0], [0, -1000000000, 0, 0],
              [0, 0, 1000000000, 0], [0, 0, -1000000000, 0],
              [0, 0, 0, 1000000000], [0, 0, 0, -1000000000]]),
    document([[-1, -1, -1, -1], [1, 1, 1, 1], [1, -1, 1, -1], [-1, 1, -1, 1]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(-1000000000, 1000000000) for _ in range(4)]
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    index = 0
    for first in range(4):
        for second in range(4):
            yield (f"g{index:03d}",
                   document([[first, 0, 0, 0], [second, 1, -1, 2]]))
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "opposite_corners", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1.0 1.0 2.0 0.5 \n 1.0 1.0 0.5 2.0 \n",
    "2\r\n1.0 1.0 2.0 0.5\r\n1.0 1.0 0.5 2.0\r\n",
    "2\n\t1.0\t1.0\t2.0\t0.5\n\t1.0\t1.0\t0.5\t2.0\n",
])
suite.add_many("11_state", [
    document([[1, 2, 3, 4], [5, 6, 7, 8]]),
    document([[5, 6, 7, 8], [1, 2, 3, 4]]),
])
suite.add_many("12_numeric", [
    document([[-1000000000, 1000000000, -1000000000, 1000000000],
              [1000000000, -1000000000, 1000000000, -1000000000]]),
    document([[-1000000000.0, -999999999.5, 999999999.5, 1000000000.0],
              [1000000000.0, 999999999.5, -999999999.5, -1000000000.0]]),
])
suite.add("13_long_run", "repeating_cycle", document(
    [[index % 10, index % 7, index % 5, index % 3] for index in range(100000)]))
suite.add("14_extreme", "half_extremes", document(
    [[-1000000000] * 4] * 50000 + [[1000000000] * 4] * 50000))
suite.add("15_envelope", "no_final_newline",
          "2\n1.0 1.0 2.0 0.5\n1.0 1.0 0.5 2.0", raw=True)
suite.add("15_envelope", "trailing_spaces",
          "2  \n1.0 1.0 2.0 0.5   \n1.0 1.0 0.5 2.0  \n")
suite.skip("16_recursion", "there is no recursion or chain: the solution is sixteen sign accumulators")
suite.skip("17_memory", "the state is sixteen scalars regardless of N and the input is streamed point by point")
suite.add("18_precision", "dyadic_fractions", document(
    [[0.125, -0.25, 0.375, -0.0625], [-0.125, 0.25, -0.375, 0.0625],
     [0.5, 0.5, 0.5, 0.5]]))
suite.skip("19_collision", "no hashing or keyed container is used, only sixteen signed coordinate sums")
suite.add("20_heuristic_trap", "coordinate_range_overestimate", document(
    [[0, 0, 0, 0], [4, 4, 4, 4], [8, 0, 0, 0], [0, 8, 0, 0]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
