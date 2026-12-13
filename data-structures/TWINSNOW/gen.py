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

TWIN = "Twin snowflakes found.\n"
ALIKE = "No two snowflakes are alike.\n"
SAMPLE = "2\n1 2 3 4 5 6\n3 4 5 6 1 2\n"


def canonical(values):
    best = None
    for base in (tuple(values), tuple(values[::-1])):
        doubled = base + base
        for shift in range(6):
            candidate = doubled[shift:shift + 6]
            if best is None or candidate < best:
                best = candidate
    return best


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    position = 1
    seen = set()
    twin = False
    for _ in range(count):
        values = tuple(int(token) for token in tokens[position:position + 6])
        position += 6
        key = canonical(values)
        if key in seen:
            twin = True
        seen.add(key)
    return TWIN if twin else ALIKE


def document(flakes):
    lines = [str(len(flakes))]
    lines.extend(" ".join(str(arm) for arm in flake) for flake in flakes)
    return "\n".join(lines) + "\n"


def rotated(flake, shift):
    return [flake[(index + shift) % 6] for index in range(6)]


def reflected(flake):
    return list(reversed(flake))


assert oracle(SAMPLE) == TWIN

MAX_FLAKES = [[9900000 + index, 9999999, 9999999, 9999999, 9999999, 9999999]
              for index in range(100000)]
MAX_INPUT = document(MAX_FLAKES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[9999998, 9999997, 9999996, 9999995, 9999994, 9999993],
                       [0, 1, 2, 3, 4, 5]])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TWINSNOW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(ALIKE.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0, 0, 0, 0, 0, 0]]),
    document([[1, 2, 3, 4, 5, 6]]),
    document([[1, 2, 3, 4, 5, 6], [4, 5, 6, 1, 2, 3]]),
    document([[1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 7]]),
])
suite.add_many("03_boundary", [
    document([[0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1]]),
    document([[9999999, 9999999, 9999999, 9999999, 9999999, 9999999]]),
    document([[0, 9999999, 0, 9999999, 0, 9999999],
              [9999999, 0, 9999999, 0, 9999999, 0]]),
])
suite.add_many("04_structured", [
    document([[1, 2, 3, 4, 5, 6], [6, 5, 4, 3, 2, 1], [2, 3, 4, 5, 6, 1]]),
    document([[5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 6]]),
    document([[7, 7, 7, 8, 8, 8], [8, 8, 8, 7, 7, 7], [7, 8, 7, 8, 7, 8]]),
])
suite.add_many("05_adversarial", [
    document([rotated([1, 2, 3, 4, 5, 6], shift) for shift in range(6)]
             + [reflected(rotated([1, 2, 3, 4, 5, 6], shift)) for shift in range(6)]),
    document([[index, index + 1, index + 2, index + 3, index + 4, index + 5]
              for index in range(200)]),
    document([[1000000 + index, 2000000, 3000000, 4000000, 5000000, 6000000]
              for index in range(199)] + [[1000000, 2000000, 3000000, 4000000, 5000000, 6000000]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(0, 3) if rng.random() < 0.5 else rng.randint(0, 9999999)
      for _ in range(6)] for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=40)


def exhaustive_blocks():
    flakes = [[(mask >> bit) & 1 for bit in range(6)] for mask in range(64)]
    small = flakes[:8]
    pairs = [([small[first], small[second]]) for first in range(8) for second in range(first + 1, 8)]
    for index in range(0, len(pairs), 2):
        yield f"g{index:03d}", document(pairs[index] + pairs[index + 1])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_seven_digit_distinct", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alike_message", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2  3  4  5  6 \n 6 5 4 3 2 1 \n",
    "2\r\n1 2 3 4 5 6\r\n3 4 5 6 1 2\r\n",
    "1\n1\t2\t3\t4\t5\t6\n",
])
suite.add_many("11_state", [
    document([[10, 20, 30, 40, 50, 60]] + [[index, 100, 200, 300, 400, 500] for index in range(50)]
             + [[10, 20, 30, 40, 50, 60]]),
    document([[10, 20, 30, 40, 50, 60], rotated([10, 20, 30, 40, 50, 60], 4)]),
    document([[10, 20, 30, 40, 50, 60], reflected([10, 20, 30, 40, 50, 60])]),
])
suite.add_many("12_numeric", [
    document([[0, 0, 0, 0, 0, 0], [9999999, 9999999, 9999999, 9999999, 9999999, 9999999]]),
    document([[9999999, 9999999, 9999999, 9999999, 9999999, 9999999],
              [9999999, 9999999, 9999999, 9999999, 9999999, 9999999]]),
])
suite.add("13_long_run", "same_flake_max_times", document([[1234567] * 6] * 100000))
suite.add("14_extreme", "twin_at_the_end", document(
    [[7000000, 8000000, 9000000, 1000000, 2000000, 3000000]]
    + [[9600000 + index, 9999998, 9999998, 9999998, 9999998, 9999998]
       for index in range(99998)]
    + [rotated([7000000, 8000000, 9000000, 1000000, 2000000, 3000000], 3)]))
suite.add("15_envelope", "no_final_newline", "2\n1 2 3 4 5 6\n6 5 4 3 2 1", raw=True)
suite.add_many("15_envelope", [
    "2\n0000001 2 3 4 5 6\n1 2 3 4 5 6\n",
    "1\n1 2 3 4 5 6   \n",
])
suite.add("17_memory", "distinct_keys_max", document(
    [[9700000 + index, 9999997, 9999997, 9999997, 9999997, 9999997] for index in range(100000)]))
suite.add_many("19_collision", [
    document([[index, 1000000 - index, 500000, 500000, 500000, 500000] for index in range(1000)]),
    document([rotated([3, 1, 4, 1, 5, 9], shift) for shift in range(6)] * 100),
])
suite.add_many("20_heuristic_trap", [
    document([[1, 2, 3, 4, 5, 6], [6, 5, 4, 3, 2, 1]]),
    document([[1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 6, 5]]),
    document([[2, 2, 2, 2, 2, 3], [3, 2, 2, 2, 2, 2]]),
])
suite.skip("16_recursion", "canonicalization is a fixed loop over twelve rotations")
suite.skip("18_precision", "arm lengths are integers below 10^7, with no arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
