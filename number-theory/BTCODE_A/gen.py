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

SAMPLE = "1\n1 1 2 2\n"
LIMIT = 10 ** 10


def pair_gcd(first, second):
    return math.gcd(abs(first), abs(second))


def reachable(source, target):
    source_gcd = pair_gcd(source[0], source[1])
    target_gcd = pair_gcd(target[0], target[1])
    if source_gcd == 0:
        return target_gcd == 0
    if target_gcd == 0 or target_gcd % source_gcd != 0:
        return False
    ratio = target_gcd // source_gcd
    return ratio & (ratio - 1) == 0


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        values = [int(tokens[position + offset]) for offset in range(4)]
        position += 4
        lines.append("YES" if reachable(values[:2], values[2:]) else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\n"


def document(cases):
    text = f"{len(cases)}\n"
    for xs, ys, xd, yd in cases:
        text += f"{xs} {ys} {xd} {yd}\n"
    return text


generator = random.Random(20261214)
MAX_CASES = [[-LIMIT, LIMIT, -LIMIT, LIMIT] for _ in range(25)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
YES_CASES = [[1, 1, 2, 2], [1, 0, 2, 0], [3, 6, 6, 3], [5, 5, 20, 20], [7, 0, 14, 0]]
YES_CASES = (YES_CASES * 5)[:25]
MAX_OUTPUT = document(YES_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "YES\n" * 25

suite = Suite("BTCODE_A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0, 0, 0, 0]]),
    document([[0, 0, 1, 0]]),
    document([[1, 0, 0, 0]]),
    document([[1, 1, 1, 1]]),
    document([[0, 0, -5, 7]]),
])
suite.add_many("03_boundary", [
    document([[-LIMIT, -LIMIT, LIMIT, LIMIT]]),
    document([[LIMIT, 0, 0, LIMIT]]),
    document([[1, 0, 2 ** 33, 0]]),
    document([[1, 0, 2 ** 33 + 1, 0]]),
])
suite.add_many("04_structured", [
    document([[3, 6, 6, 3], [6, 3, 3, 6], [2, 4, 4, 2], [-3, 6, 6, -3]]),
    document([[8, 8, 8, 8], [8, 8, 8, 8], [2, 2, 2, 2]]),
    document([[1, 2, 3, 4], [4, 3, 2, 1], [1, 3, 2, 4], [4, 2, 3, 1]]),
])
suite.add_many("05_adversarial", [
    document([[1, 0, 3, 0]]),
    document([[1, 0, 9, 0]]),
    document([[3, 0, 1, 0]]),
    document([[6, 3, 9, 9]]),
    document([[1, 1, 0, 0]]),
    document([[LIMIT, LIMIT, 9999999999, 9999999999]]),
])
suite.random_cases(lambda rng, count: document(
    [[rng.randint(-LIMIT, LIMIT), rng.randint(-LIMIT, LIMIT),
      rng.randint(-LIMIT, LIMIT), rng.randint(-LIMIT, LIMIT)]
     for _ in range(rng.randint(1, 25))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    points = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 2), (2, 0), (3, 0), (6, 0)]
    cases = [[sx, sy, dx, dy]
             for sx, sy in points for dx, dy in points]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_five_extremes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1  1  2  2 \n",
    "1\r\n1 1 2 2\r\n",
    "1\n\t1\t1\t2\t2\n",
])
suite.add_many("11_state", [
    document([[1, 2, 1, 2], [1, 2, 1, 2]]),
    document([[1, 2, 2, 1], [2, 1, 1, 2]]),
])
suite.add_many("12_numeric", [
    document([[LIMIT, LIMIT, -LIMIT, -LIMIT]]),
    document([[LIMIT, LIMIT, LIMIT, 0]]),
    document([[LIMIT, -LIMIT, LIMIT, LIMIT]]),
])
suite.add("13_long_run", "twenty_five_yes", document([[1, 0, 2, 0]] * 25))
suite.add("14_extreme", "combined_maxima", document([
    [LIMIT, -LIMIT, -LIMIT, LIMIT],
    [-LIMIT, LIMIT, LIMIT, -LIMIT],
    [LIMIT, -LIMIT, LIMIT, -LIMIT],
    [-LIMIT, LIMIT, -LIMIT, LIMIT],
    [LIMIT, 0, -LIMIT, 0],
    [0, LIMIT, 0, -LIMIT],
    [-LIMIT, -LIMIT, LIMIT, LIMIT],
    [LIMIT, LIMIT, -LIMIT, -LIMIT],
    [LIMIT, 1, -LIMIT, 1],
    [1, LIMIT, 1, -LIMIT],
    [-LIMIT, 1, LIMIT, 1],
    [1, -LIMIT, 1, LIMIT],
    [LIMIT, LIMIT, LIMIT, -LIMIT],
    [-LIMIT, -LIMIT, -LIMIT, LIMIT],
    [LIMIT, -1, LIMIT, 1],
    [-1, LIMIT, 1, LIMIT],
]))
suite.add("15_envelope", "no_final_newline", "1\n1 1 2 2", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n01 001 002 0002\n")
suite.add("15_envelope", "trailing_spaces", "1\n1 1 2 2   \n")
suite.skip("16_recursion", "the Euclidean reduction is iterative, so recursion depth is constant")
suite.skip("17_memory", "only four 64-bit coordinates per case are stored, no large allocation")
suite.add_many("18_precision", [
    document([[2 ** 33, 0, 1, 0]]),
    document([[1, 0, 2 ** 33 - 1, 0]]),
])
suite.skip("19_collision", "the decision uses only gcd and a power-of-two test, no hashing anywhere")
suite.add_many("20_heuristic_trap", [
    document([[1, 0, 3, 0], [1, 0, 5, 0], [1, 0, 6, 0]]),
    document([[1, 1, 3, 3], [1, 1, 12, 12], [1, 1, 8, 8]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
