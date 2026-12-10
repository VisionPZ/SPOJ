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

MODULUS = 10007
LARGEST_CASE = 10 ** 6
CASE_LIMIT = 20
MAX_INPUT_BYTES = len(f"{CASE_LIMIT}\n" + f"{LARGEST_CASE}\n" * CASE_LIMIT)
MAX_OUTPUT_BYTES = (len(str(MODULUS - 1)) + 1) * CASE_LIMIT

SAMPLE_INPUT = "2\n1\n2\n"
SAMPLE_OUTPUT = "1\n3\n"


def brute_parking_count(size):
    total = 0
    for sequence in itertools.product(range(1, size + 1), repeat=size):
        occupied = [False] * (size + 1)
        parked = True
        for preference in sequence:
            slot = preference
            while slot <= size and occupied[slot]:
                slot += 1
            if slot > size:
                parked = False
                break
            occupied[slot] = True
        if parked:
            total += 1
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    answers = []
    for index in range(case_count):
        position = index + 1
        if position >= len(tokens):
            break
        size = int(tokens[position])
        answers.append(str(pow(size + 1, size - 1, MODULUS)))
    return "\n".join(answers) + ("\n" if answers else "")


def make_input(sizes):
    return str(len(sizes)) + "\n" + "".join(f"{size}\n" for size in sizes)


def max_output_sizes():
    return [1000000, 999220, 998731, 998719, 996707, 994786, 992913, 992196,
            990598, 989928, 989829, 989801, 988891, 988283, 983375, 980684,
            978896, 977756, 977000, 973708]


def reversed_max_output_sizes():
    sizes = max_output_sizes()
    return sizes[1:] + sizes[:1]


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
for probe_size in range(1, 7):
    assert brute_parking_count(probe_size) % MODULUS == pow(
        probe_size + 1, probe_size - 1, MODULUS)
assert oracle("1\n10006\n") == "0\n"
assert oracle("1\n10007\n") == "1\n"
assert oracle("1\n1000000\n") == "3214\n"
assert len(make_input([LARGEST_CASE] * CASE_LIMIT).encode()) == MAX_INPUT_BYTES
assert len(oracle(make_input(max_output_sizes())).encode()) >= MAX_OUTPUT_BYTES * 9 // 10

suite = Suite("PB", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_INPUT)
suite.add_many("02_tiny", [
    "1\n1\n",
    "1\n2\n",
    "1\n3\n",
    "2\n2\n1\n",
    "3\n1\n2\n3\n",
    "5\n5\n4\n3\n2\n1\n",
    make_input([1] * CASE_LIMIT),
])
suite.add_many("03_boundary", [
    make_input([4]),
    make_input([LARGEST_CASE]),
    make_input([LARGEST_CASE - 1]),
    make_input([10005]),
    make_input([10006]),
    make_input([10007]),
    make_input([10008]),
    make_input([20013]),
    make_input([30020]),
    make_input([10006, 20013, 30020]),
    make_input([LARGEST_CASE, LARGEST_CASE - 1, 100000, 10000]),
])
suite.add_many("04_structured", [
    make_input([500] * CASE_LIMIT),
    make_input(list(range(100, 120))),
    make_input(list(range(120, 100, -1))),
    make_input([1, LARGEST_CASE] * 10),
    make_input([10006, 10007] * 10),
    make_input([999999 - index for index in range(CASE_LIMIT)]),
    make_input([index * index + 1 for index in range(CASE_LIMIT)]),
])
suite.add_many("05_adversarial", [
    make_input([10006 + MODULUS * index for index in range(CASE_LIMIT)]),
    make_input([1 + (MODULUS - 1) * index for index in range(CASE_LIMIT)]),
    make_input([LARGEST_CASE - index for index in range(CASE_LIMIT)]),
])
for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    values = [rng.randint(1, LARGEST_CASE) for _ in range(200)]
    for block_index in range(10):
        suite.add("06_random", f"s{seed:02d}_b{block_index:02d}",
                  make_input(values[block_index * CASE_LIMIT:(block_index + 1) * CASE_LIMIT]),
                  seed=seed)
def exhaustive_blocks():
    for start in range(1, 201, CASE_LIMIT):
        yield f"group{start // CASE_LIMIT:02d}", make_input(
            list(range(start, start + CASE_LIMIT)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", make_input([LARGEST_CASE] * CASE_LIMIT))
suite.add("09_max_output", "wide", make_input(max_output_sizes()))
suite.add_many("10_format", [
    "2\r\n1\r\n2\r\n",
    "2\n\n1\n\n2\n",
    "  2  \n  1   2  \n",
    "2\n00001\n000002\n",
    "\n\n2\n1\n2\n\n\n",
    "1\n1\n1\n2\n",
])
suite.add_many("11_state", [
    make_input([777] * CASE_LIMIT),
    make_input([777, 10006] * 10),
    make_input([index % 97 + 500 for index in range(CASE_LIMIT)]),
    make_input([LARGEST_CASE, 1] * 10),
])
suite.add_many("12_numeric", [
    make_input([10006, 20013, 30020, 40027]),
    make_input([10007, 10008, 1, 2]),
    make_input([LARGEST_CASE, LARGEST_CASE - 10006, LARGEST_CASE - 10007]),
])
suite.add("13_long_run", "many_max", make_input([LARGEST_CASE] * 19 + [LARGEST_CASE - 1]))
suite.add("14_extreme", "combined", make_input(reversed_max_output_sizes()))
suite.add_many("15_envelope", [
    "1\n0000000001\n",
    "1\n" + "0" * 1000 + "1\n",
    "2\t1\t2\t",
    " 2 \n 1 \n 2 \n",
    "1\n2\n\n\n",
    "2\n1\n2\n1\n3\n",
])
suite.add("15_envelope", "no_newline", "1\n1", raw=True)
suite.skip(
    "16_recursion",
    "The program is a flat loop over cases with no recursive call, and the statement defines no nested structure.",
)
suite.skip(
    "17_memory",
    "The program holds only the tiny input and output buffers; the statement defines no large table or data structure.",
)
suite.skip(
    "18_precision",
    "Every value is an exact integer and each answer is a modular remainder, so no floating-point rounding step exists.",
)
suite.skip(
    "19_collision",
    "The program uses no hash container or keyed lookup, so anti-hash inputs cannot change its behavior.",
)
suite.skip(
    "20_heuristic_trap",
    "The answer is the closed-form power of n+1; there is no greedy or approximate choice to trap.",
)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
