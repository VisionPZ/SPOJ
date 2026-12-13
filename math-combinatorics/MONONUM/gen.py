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

SAMPLE = "2\n1\n2\n"


def counts(n):
    increasing = 1
    for factor in range(1, 9):
        increasing = increasing * (n + factor) // factor
    decreasing = increasing * (n + 9) // 9 - 1
    return increasing, decreasing


def brute_counts(n):
    increasing = 0
    decreasing = 0
    for digits in itertools.product(range(10), repeat=n):
        if digits[0] == 0:
            continue
        if all(digits[i] <= digits[i + 1] for i in range(n - 1)):
            increasing += 1
        if all(digits[i] >= digits[i + 1] for i in range(n - 1)):
            decreasing += 1
    return increasing, decreasing


for length in range(1, 5):
    assert counts(length) == brute_counts(length), length


def answer(n):
    increasing, decreasing = counts(n)
    scaled = (2 * decreasing * 1000000 + increasing) // (2 * increasing)
    return f"{scaled // 1000000}.{scaled % 1000000:06d}"


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        lines.append(answer(n))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1.000000\n1.200000\n"


def document(values):
    text = f"{len(values)}\n"
    for n in values:
        text += f"{n}\n"
    return text


MAX_INPUT = document([1000000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999999] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 80006
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 140000

suite = Suite("MONONUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 1, 1]),
    document([10]),
    document([100]),
])
suite.add_many("03_boundary", [
    document([9]),
    document([999999]),
    document([1000000]),
    document([99999]),
    document([100000]),
    document([100001]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([7] * 50),
    document([1, 1000000] * 50),
])
suite.add_many("05_adversarial", [
    document([100, 101] * 5000),
    document([999999, 1000000] * 5000),
    document([1] * 10000),
    document([8, 17, 26, 35, 44, 53, 62, 71, 80, 89] * 1000),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000) for _ in range(rng.randint(1, 50))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 401))
    for index in range(0, len(values), 40):
        yield f"g{index:03d}", document(values[index:index + 40])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_longest", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 2 \n",
    "2\r\n1\r\n2\r\n",
    "\n\n2\n\n1\n\n2\n\n",
])
suite.add_many("11_state", [
    document([50, 50, 50]),
    document([1000000, 1, 1000000, 1]),
    document([2, 1]),
])
suite.add_many("12_numeric", [
    document([1000000] * 10),
    document([100, 101, 1000, 1001]),
    document([999999, 999998]),
])
suite.add("13_long_run", "max_repeated", document([1000000] * 9999 + [1]))
suite.add("14_extreme", "combined_maxima", document([1000000, 1] * 5000))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\n")
suite.add("15_envelope", "leading_zeros", "2\n000001\n000002\n")
suite.add("15_envelope", "trailing_spaces", "1\n3   \n")
suite.skip("16_recursion", "there is no recursion in this closed-form counting")
suite.skip("17_memory", "the whole state is one counter per test case")
suite.skip("18_precision", "the ratio is rounded with exact integer arithmetic")
suite.skip("19_collision", "no hashing or lookup tables are used here")
suite.skip("20_heuristic_trap", "the closed form is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
