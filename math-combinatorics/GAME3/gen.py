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

SAMPLE = "4\n2\n3\n4\n5\n"
MAX_N = 10 ** 15


def winner(target):
    while target > 5 and target % 2 == 1:
        target = (target + 3) // 4
    return "Ivica" if target == 3 else "Marica"


def brute(target):
    win = [False] * (target + 1)
    for value in range(target - 2, 0, -1):
        best = False
        if value + 1 < target and not win[value + 1]:
            best = True
        elif 2 * value < target and not win[2 * value]:
            best = True
        win[value] = best
    return "Ivica" if win[1] else "Marica"


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    lines = [winner(int(token)) for token in tokens[1:1 + case_count]]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Marica\nIvica\nMarica\nMarica\n"
for target in range(2, 1200):
    assert winner(target) == brute(target), target
checker = random.Random(20261512)
for _ in range(60):
    target = checker.randint(2, 20000)
    assert winner(target) == brute(target), target


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


MAX_INPUT = document([MAX_N] * 5)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([MAX_N - 2] * 5)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 87
assert len(MAX_INPUT_EXPECTED.encode("ascii")) == 35
assert MAX_OUTPUT_EXPECTED == "Marica\n" * 5

suite = Suite("GAME3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([2]),
    document([3]),
    document([4]),
    document([5]),
    document([6]),
    document([10]),
])
suite.add_many("03_boundary", [
    document([MAX_N]),
    document([MAX_N - 1]),
    document([7]),
    document([8]),
    document([9]),
])
suite.add_many("04_structured", [
    document([3, 9, 11, 33, 35]),
    document([41, 43, 129, 131, 137]),
    document([6, 6, 6, 6, 6]),
    document([35, 33, 11, 9, 3]),
    document([2, 3, 2, 3, 2]),
])
suite.add_many("05_adversarial", [
    document([2 * 4 ** 24 + 1]),
    document([4 ** 24 + 1]),
    document([MAX_N - 3]),
    document([2 ** 40 + 1]),
])


def random_block(rng, count):
    return document([rng.randint(2, MAX_N) for _ in range(rng.randint(1, 5))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(2, 62))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_maximum", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_marica", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n",
    "1\r\n3\r\n",
    "2\t\n9\t3\n",
    "2\n9\n\n3\n",
])
suite.add_many("11_state", [
    document([3, 3]),
    document([9, 3]),
    document([3, 9]),
    document([MAX_N, MAX_N]),
])
suite.add_many("12_numeric", [
    document([MAX_N, MAX_N - 1]),
    document([MAX_N - 1, MAX_N]),
])
suite.add("13_long_run", "max_repeated", document([MAX_N - 1] * 5))
suite.add("14_extreme", "combined_maxima",
          document([MAX_N, MAX_N - 1, MAX_N, MAX_N - 1, MAX_N]))
suite.add("15_envelope", "no_final_newline", "1\n9", raw=True)
suite.add("15_envelope", "tabs", "2\n9\t3\n")
suite.add("16_recursion", "deep_chain", document([4 ** 23 + 1]))
suite.skip("17_memory", "the whole game state is one 64-bit number, so nothing is allocated")
suite.skip("18_precision", "N stays below 10^15 and every step is exact integer arithmetic in 64 bits")
suite.skip("19_collision", "no hashing, keyed lookup or random choice is used anywhere")
suite.add_many("20_heuristic_trap", [
    document([13]),
    document([7, 13]),
    document([15, 17]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
