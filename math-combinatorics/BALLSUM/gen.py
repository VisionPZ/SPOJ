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

LIMIT = 10 ** 9
SAMPLE = "3 2\n100 5\n10 6\n-1 -1\n"


def brute(ball_count, limit):
    favorable = 0
    for first in range(1, ball_count + 1):
        for second in range(first + 1, ball_count + 1):
            if first + second <= limit:
                favorable += 1
    return favorable


def favorable_pairs(ball_count, limit):
    half = (limit - 1) // 2 if limit >= 2 else 0
    return half * (limit - half - 1)


for probe_n in range(0, 201):
    for probe_k in range(0, probe_n + 1):
        assert favorable_pairs(probe_n, probe_k) == brute(probe_n, probe_k), (probe_n, probe_k)


def answer(ball_count, limit):
    favorable = favorable_pairs(ball_count, limit)
    total = ball_count * (ball_count - 1) // 2
    if favorable == 0:
        return "0"
    divisor = math.gcd(favorable, total)
    favorable //= divisor
    total //= divisor
    if favorable == total:
        return "1"
    return f"{favorable}/{total}"


def oracle(text):
    tokens = [int(token) for token in text.split()]
    position = 0
    lines = []
    while True:
        ball_count = tokens[position]
        limit = tokens[position + 1]
        position += 2
        if ball_count == -1 and limit == -1:
            break
        lines.append(answer(ball_count, limit))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n2/2475\n2/15\n"


def document(pairs):
    return "".join(f"{ball_count} {limit}\n" for ball_count, limit in pairs) + "-1 -1\n"


generator = random.Random(20261212)
MAX_PAIRS = [(LIMIT, generator.randint(0, LIMIT)) for _ in range(1000)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
WIDE_PAIRS = [(LIMIT, LIMIT)] * 1000
WIDE_INPUT = document(WIDE_PAIRS)
WIDE_EXPECTED = oracle(WIDE_INPUT)

suite = Suite("BALLSUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED), len(WIDE_EXPECTED)))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 0)]),
    document([(2, 2)]),
    document([(3, 2)]),
    document([(4, 4)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT - 1)]),
    document([(LIMIT, 0)]),
    document([(LIMIT, 1)]),
    document([(2, 1)]),
])
suite.add_many("04_structured", [
    document([(100000, 50000), (100000, 100000), (100000, 0)]),
    document([(10, limit) for limit in range(11)]),
    document([(999999999, 999999999)]),
])
suite.add_many("05_adversarial", [
    document([(LIMIT, 3)]),
    document([(LIMIT, LIMIT)]),
    document([(LIMIT, 999999998)]),
])
suite.random_cases(lambda rng, count: document(
    [(lambda ball_count: (ball_count, rng.randint(0, ball_count)))(rng.randint(0, LIMIT))
     for _ in range(rng.randint(1, 5))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(ball_count, limit) for ball_count in range(0, 21) for limit in range(0, ball_count + 1)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_pairs", WIDE_INPUT, expected=WIDE_EXPECTED)
suite.add_many("10_format", [
    " 3  2 \n 100  5 \n -1  -1 \n",
    "3 2\r\n100 5\r\n-1 -1\r\n",
])
suite.add_many("11_state", [
    document([(10, 6), (10, 6)]),
    document([(10, 6), (6, 10)]),
])
suite.add("12_numeric", "single_max_pair", document([(LIMIT, LIMIT), (LIMIT - 1, LIMIT)]))
suite.add("13_long_run", "repeat_max", document([(LIMIT, LIMIT)] * 500))
suite.add("14_extreme", "combined_maxima", document(
    [(LIMIT, LIMIT), (LIMIT, LIMIT - 1), (LIMIT - 1, LIMIT - 1)] + MAX_PAIRS[:100]))
suite.add("15_envelope", "no_final_newline", "3 2\n-1 -1", raw=True)
suite.add("15_envelope", "tabs", "3\t2\n-1\t-1\n")
suite.add("15_envelope", "leading_zeros", "003 002\n-1 -1\n")
suite.skip("16_recursion", "the answer is a closed form over two integers")
suite.skip("17_memory", "only a handful of 64-bit values are stored")
suite.add("18_precision", "fraction_reduction", document(
    [(4, 4), (6, 5), (12, 7), (1000000000, 1000000000)]))
suite.skip("19_collision", "the solution uses integer arithmetic and no hashing")
suite.add("20_heuristic_trap", "small_limit", document([(100, 5)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
