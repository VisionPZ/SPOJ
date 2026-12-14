#!/usr/bin/env python3
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "4\n2 1 5 3\n"


def document(weights):
    return f"{len(weights)}\n" + "".join(f"{weight}\n" for weight in weights)


def formula(weights):
    total = sum(weights)
    if total == 0:
        return 0
    divisor = 0
    for weight in weights:
        divisor = math.gcd(divisor, weight)
    scaled_total = total // divisor
    reachable = 1
    counts = Counter(weight // divisor for weight in weights if weight)
    for weight in sorted(counts):
        remaining = counts[weight]
        chunk = 1
        while remaining > 0:
            take = min(chunk, remaining)
            reachable |= reachable << (take * weight)
            remaining -= take
            chunk <<= 1
    half = scaled_total // 2
    low = reachable & ((1 << (half + 1)) - 1)
    best = low.bit_length() - 1
    return (scaled_total - 2 * best) * divisor


def brute(weights):
    total = sum(weights)
    reachable = {0}
    for weight in weights:
        reachable |= {partial + weight for partial in reachable}
    return min(abs(total - 2 * partial) for partial in reachable)


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(0, 8)
    values = [generator.randint(0, 12) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    weights = [int(token) for token in tokens[1:1 + count]]
    assert len(weights) == count
    return f"{formula(weights)}\n"


assert oracle(SAMPLE) == "1\n"


generator = random.Random(20261214)
MAX_INPUT = document([1000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 50006
assert MAX_OUTPUT_EXPECTED == "1000\n"

suite = Suite("JBIRDS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([0, 1]),
    document([1, 1]),
    document([1, 2]),
])
suite.add_many("03_boundary", [
    document([]),
    document([0]),
    document([999]),
    document([999, 1000, 1000]),
    document([0] * 10000),
    document([1] * 10000),
    document([999] * 3),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([500] * 1000),
    document([7] * 999 + [3]),
    document([0, 1000] * 500),
])
suite.add_many("05_adversarial", [
    document([8, 7, 6, 5, 4]),
    document([6, 5, 5, 4, 4]),
    document([999, 1000] * 5000),
    document([1] + [1000] * 9999),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(0, 1000) for _ in range(rng.randint(1, 300))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    used = {(0, 1), (1, 1), (1, 2)}
    for first in range(5):
        for second in range(first, 5):
            if (first, second) in used:
                continue
            yield f"pair{index:03d}", document([first, second])
            index += 1
    for first in range(3):
        for second in range(first, 3):
            for third in range(second, 3):
                yield f"triple{index:03d}", document([first, second, third])
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_weights", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_max_weight", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 2  1  5  3 \n",
    "4\r\n2\r\n1\r\n5\r\n3\r\n",
    "4\n\t2\t1\t5\t3\n",
])
suite.add_many("11_state", [
    document([7] * 100),
    document([13] * 101),
])
suite.add_many("12_numeric", [
    document([1000] * 100),
    document([0] * 9999 + [1000]),
])
suite.add("13_long_run", "ten_thousand_ones", document([1] * 9999))
suite.add("14_extreme", "max_count_max_sum_coprime",
          document([1000] * 9999 + [999]))
suite.add("15_envelope", "no_final_newline", "4\n2 1 5 3", raw=True)
suite.add_many("15_envelope", [
    "4\n0002 0001 0005 0003\n",
    "4\n2 1 5 3 \n",
])
suite.skip("16_recursion", "the subset-sum loop is iterative and has no recursion")
suite.add("17_memory", "full_bit_width", document([999] * 9999 + [1]))
suite.skip("18_precision", "all sums are exact integers below 10^8 with no rounding")
suite.skip("19_collision", "no hashing or key clustering is used in the algorithm")
suite.add("20_heuristic_trap", "greedy_partition_fails", document([6, 4, 4, 3, 3, 2]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
