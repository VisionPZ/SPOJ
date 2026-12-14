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

MOD = 1000000007
FULL20 = (1 << 20) - 1
SAMPLE1 = "3 3\n3 1 2 3\n3 1 2 3\n3 1 2 3\n"
SAMPLE2 = "3 3\n1 1\n1 2\n1 3\n"
SAMPLE3 = "4 5\n2 2 3\n2 1 2\n4 1 2 3 5\n4 1 2 4 5\n"


def document(m, masks):
    lines = [f"{len(masks)} {m}"]
    for mask in masks:
        toys = [str(index + 1) for index in range(m) if mask >> index & 1]
        lines.append(" ".join([str(len(toys))] + toys))
    return "\n".join(lines) + "\n"


def brute(masks, m):
    full = (1 << m) - 1
    total = 0
    for chosen in range(1 << len(masks)):
        union = 0
        bits = chosen
        index = 0
        while bits:
            if bits & 1:
                union |= masks[index]
            bits >>= 1
            index += 1
        if union == full:
            total += 1
    return str(total % MOD) + "\n"


def subset_sum(masks, m):
    size = 1 << m
    exact = [0] * size
    for mask in masks:
        exact[mask] += 1
    for bit in range(m):
        step = 1 << bit
        for base in range(0, size, step << 1):
            for index in range(base, base + step):
                exact[index + step] += exact[index]
    n = len(masks)
    power = [1] * (n + 1)
    for index in range(1, n + 1):
        power[index] = power[index - 1] * 2 % MOD
    answer = 0
    for mask in range(size):
        if (m - bin(mask).count("1")) & 1:
            answer -= power[exact[mask]]
        else:
            answer += power[exact[mask]]
    return str(answer % MOD) + "\n"


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    masks = []
    position = 2
    for _ in range(n):
        count = int(tokens[position])
        position += 1
        mask = 0
        for _ in range(count):
            mask |= 1 << (int(tokens[position]) - 1)
            position += 1
        masks.append(mask)
    if n <= 16:
        return brute(masks, m)
    return subset_sum(masks, m)


assert oracle(SAMPLE1) == "7\n"
assert oracle(SAMPLE2) == "1\n"
assert oracle(SAMPLE3) == "6\n"

for trial in range(300):
    checker = random.Random(4100 + trial)
    m = checker.randint(1, 8)
    n = checker.randint(1, 10)
    masks = [checker.randrange(1 << m) for _ in range(n)]
    assert brute(masks, m) == subset_sum(masks, m), (m, masks)

TOY_LINE = "20 " + " ".join(str(index) for index in range(1, 21)) + "\n"
MAX_INPUT = "1000000 20\n" + TOY_LINE * 1000000
MAX_INPUT_EXPECTED = str((pow(2, 1000000, MOD) - 1) % MOD) + "\n"

MAX_OUTPUT_BOXES = [
    "7 1 2 3 5 6 7 8",
    "6 2 3 6 7 8 9",
    "6 1 2 4 6 8 10",
    "4 1 2 4 10",
    "3 1 2 10",
    "3 1 6 9",
    "4 3 4 6 9",
    "3 4 6 7",
    "5 1 7 8 9 10",
    "4 4 6 8 9",
    "6 3 4 6 8 9 10",
    "3 3 6 8",
    "5 4 5 7 8 10",
    "4 2 4 6 7",
    "3 3 5 10",
    "8 1 3 4 5 6 8 9 10",
    "3 1 2 8",
    "6 1 2 5 6 9 10",
    "6 1 3 4 5 6 7",
    "2 4 9",
    "4 3 4 7 8",
    "6 4 5 6 7 9 10",
    "3 1 8 10",
    "4 4 6 7 9",
    "3 5 7 9",
    "5 1 2 3 7 9",
    "8 1 2 3 6 7 8 9 10",
    "7 1 2 4 7 8 9 10",
    "2 7 9",
    "2 3 5",
    "5 3 6 7 8 9",
    "3 1 2 7",
    "4 1 3 6 9",
    "3 2 4 8",
    "6 2 3 4 5 8 9",
    "4 1 4 7 8",
    "5 2 6 7 8 9",
    "6 2 3 5 6 9 10",
    "3 1 5 7",
    "4 3 4 9 10",
    "3 1 3 4",
    "5 1 2 3 5 8",
    "3 3 4 10",
    "6 2 5 6 7 9 10",
    "4 1 2 5 6",
    "4 1 2 4 8",
    "6 1 6 7 8 9 10",
    "5 1 3 6 8 10",
    "6 2 4 5 6 8 9",
    "5 3 5 7 8 10",
]
MAX_OUTPUT = "50 10\n" + "\n".join(MAX_OUTPUT_BOXES) + "\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "999998730\n"

cycle = "".join(f"1 {toy}\n" for toy in range(1, 21))
EXTREME = "1000000 20\n" + cycle * 50000
EXTREME_EXPECTED = 0
for size in range(21):
    term = math.comb(20, size) * pow(2, 1000000 - size * 50000, MOD)
    if size & 1:
        EXTREME_EXPECTED -= term
    else:
        EXTREME_EXPECTED += term
EXTREME_EXPECTED = str(EXTREME_EXPECTED % MOD) + "\n"

suite = Suite("KOSARE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE1)
suite.add_many("01_sample", [SAMPLE2, SAMPLE3])
suite.add_many("02_tiny", [
    document(1, [0]),
    document(1, [1]),
    document(2, [1, 1, 1]),
    document(2, [3]),
    document(2, [0, 0, 0]),
    document(3, [3, 0, 0]),
    document(20, [FULL20]),
    document(20, [0, FULL20]),
])
suite.add_many("03_boundary", [
    document(20, [FULL20 ^ 1]),
    document(20, [(1 << 10) - 1, FULL20 ^ ((1 << 10) - 1)]),
    "100000 1\n" + "1 1\n" * 100000,
    document(1, [1 if index % 2 == 0 else 0 for index in range(100000)]),
    document(10, [0]),
])
suite.add("03_boundary", "dense_1000", "1000 20\n" + TOY_LINE * 1000,
          expected=str((pow(2, 1000, MOD) - 1) % MOD) + "\n")
suite.add_many("04_structured", [
    document(10, [(1 << 10) - 1] * 200),
    document(10, [(1 << (index % 11)) - 1 for index in range(100)]),
    document(10, [(1 << (10 - index % 11)) - 1 for index in range(100)]),
    document(8, [255 if index % 2 == 0 else 0 for index in range(1000)]),
    document(6, [index % 64 for index in range(500)]),
])
adversarial = random.Random(20261214)
suite.add_many("05_adversarial", [
    document(12, [adversarial.randrange(1 << 12) for _ in range(20000)]),
    document(10, [adversarial.randrange(1 << 10) for _ in range(50000)]),
    document(20, [0] * 10),
])
suite.add("05_adversarial", "dense_2000", "2000 20\n" + TOY_LINE * 2000,
          expected=str((pow(2, 2000, MOD) - 1) % MOD) + "\n")


def make_random(rng, count):
    if rng.random() < 0.5:
        m = rng.randint(2, 20)
        n = rng.randint(3, 12)
    else:
        m = rng.randint(1, 10)
        n = rng.randint(100, 3000)
    return document(m, [rng.randrange(1 << m) for _ in range(n)])


suite.random_cases(make_random, seeds=32, per_seed=20)


def exhaustive_blocks():
    for bits in range(8):
        yield f"m1_{bits:02d}", document(1, [(bits >> index) & 1 for index in range(3)])
    for combined in range(16):
        yield f"m2_{combined:02d}", document(2, [(combined >> (2 * index)) & 3 for index in range(2)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_dense", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 3 \n3 1 2 3 \n 1 1 \n",
    document(3, [1, 2, 4]).replace("\n", "\r\n"),
    "2 3\n3\t1\t2\t3\n1\t1\n",
    "2 3\n\n3 1 2 3\n\n1 1\n\n",
    "02 03\n03 01 02 03\n01 01\n",
])
state_a = document(10, [index % 1024 for index in range(100)])
state_b = document(10, list(reversed([index % 1024 for index in range(100)])))
assert oracle(state_a) == oracle(state_b)
suite.add_many("11_state", [
    state_a,
    state_b,
    document(6, [3, 5, 3, 5, 3, 5, 0, 0]),
    document(6, [5, 3, 0, 5, 0, 3, 5, 3]),
])
suite.add("12_numeric", "dense_500", "500 20\n" + TOY_LINE * 500,
          expected=str((pow(2, 500, MOD) - 1) % MOD) + "\n")
suite.add_many("12_numeric", [
    document(20, [1 << 19] * 1000),
    document(1, [1, 0] * 500),
])
suite.add("13_long_run", "half_million", "500000 1\n" + "1 1\n" * 500000)
suite.add("14_extreme", "million_cycle", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline", "2 2\n1 1\n1 2", expected="1\n", raw=True)
suite.add_many("15_envelope", [
    "2 2\n1\t1\n1\t2\n",
    "2 2\r\n1 1\r\n1 2\r\n",
    "2 2 \n1 1 \n1 2 \n",
])
suite.skip("16_recursion", "the counting algorithm is an iterative subset transform with no recursion")
suite.skip("17_memory", "the largest allocation is a few flat arrays of a megabyte each")
suite.skip("18_precision", "all arithmetic is exact modular integer arithmetic with no rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the algorithm")
suite.skip("20_heuristic_trap", "the inclusion-exclusion count is exact and makes no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
