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

MAX_K = 1000000
MAX_T = 10000

SAMPLE = "2\n1\n4\n"
SAMPLE_OUT = (
    "Pyramid E. Nro# 1: 1\n"
    "Tringus: 0\n"
    "Pyramid E. Nro# 2: 68\n"
    "Tringus: 24\n"
)


def pieces(level):
    pyramids = level * (2 * level * level + 1) // 3
    tringus = 2 * level * (level - 1)
    return pyramids, tringus


def total_parts(level):
    pyramids, tringus = pieces(level)
    return pyramids + tringus


for level in range(1, 200):
    pyramids, tringus = pieces(level)
    assert pyramids == (2 * level ** 3 + level) // 3
    assert tringus == 4 * (level * (level - 1) // 2)
    assert total_parts(level) == (2 * level ** 3 + 6 * level ** 2 - 5 * level) // 3
assert pieces(2) == (6, 4)
assert pieces(3) == (19, 12)
assert pieces(4) == (44, 24)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for index in range(1, int(tokens[0]) + 1):
        level = int(tokens[position])
        position += 1
        pyramids, tringus = pieces(level)
        lines.append(f"Pyramid E. Nro# {index}: {pyramids + tringus}")
        lines.append(f"Tringus: {tringus}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT


def document(cases):
    text = f"{len(cases)}\n"
    for level in cases:
        text += f"{level}\n"
    return text


MAX_INPUT = document([MAX_K] * MAX_T)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_K] * (MAX_T - 1) + [1])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PIRACON", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([MAX_K]),
    document([MAX_K - 1]),
    document([MAX_K, 1]),
    document([1, MAX_K]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([MAX_K if index % 2 else 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([MAX_K, MAX_K - 1]),
    document([MAX_K] * 50),
    document([3, 6, 999999]),
    document([1, 4, MAX_K]),
    document([2, 5, MAX_K - 1]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, MAX_K) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(1, 101))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 4 \n",
    "2\r\n1\r\n4\r\n",
    "2\n\t1\n\t4\n",
])
suite.add_many("11_state", [
    document([3, 3, 3]),
    document([MAX_K, 1, MAX_K, 1]),
])
suite.add_many("12_numeric", [
    document([MAX_K, MAX_K]),
    document([MAX_K - 1, MAX_K - 1, MAX_K - 1]),
])
suite.add("13_long_run", "ten_thousand_levels", document(list(range(1, MAX_T + 1))))
suite.add("14_extreme", "alternating_maxima",
          document([MAX_K if index % 2 == 0 else MAX_K - 1 for index in range(MAX_T)]))
suite.add("15_envelope", "no_final_newline", "2\n1\n4", raw=True)
suite.add_many("15_envelope", [
    "2\n000001\n0000004\n",
    "2\n1\t\n4\t\n",
    "2\n1 \n4 \n",
])

suite.skip("16_recursion", "the closed form has no recursion or chain to exercise")
suite.skip("17_memory", "each case needs only two 64-bit accumulators")
suite.skip("18_precision", "all arithmetic is exact in signed 64-bit integers")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the formula is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
