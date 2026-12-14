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

MOD = 1000000007
LIMIT = 10 ** 18
SAMPLE = "3\n45\n3434\n5656565\n"


def formula(vertices):
    return (2 * (vertices + 1) // 3) % MOD


def theta_brute(vertices):
    total = vertices + 1
    best = 0
    for first in range(1, total):
        for second in range(1, total - first):
            third = total - first - second
            if third >= 1:
                best = max(best, min(first + second, first + third, second + third))
    return best % MOD


for trial in range(2, 300):
    assert formula(trial) == theta_brute(trial), trial


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        lines.append(str(formula(int(tokens[position]))))
        position += 1
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "30\n2290\n3771044\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


MAX_INPUT = document([LIMIT] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

wide = []
candidate = LIMIT
while len(wide) < 1000:
    value = formula(candidate)
    if 10 ** 8 <= value < 10 ** 9:
        wide.append(candidate)
    candidate -= 1
MAX_OUTPUT = document(wide)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 10000

suite = Suite("MAXGRITH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 2, 3]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([LIMIT - 1]),
    document([1, LIMIT]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([123456789] * 1000),
])
suite.add_many("05_adversarial", [
    document([LIMIT - 2, LIMIT - 1, LIMIT]),
    document([LIMIT // 2, LIMIT // 2 + 1, LIMIT // 2 + 2]),
    document([999999999999999998, 999999999999999999]),
])

suite.random_cases(lambda rng, count: document(
    [rng.choice([rng.randint(1, LIMIT), rng.randint(1, 1000),
                 LIMIT - rng.randint(0, 100)]) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=25)


def exhaustive_blocks():
    values = list(range(1, 121))
    for index in range(0, len(values), 12):
        yield f"g{index:03d}", document(values[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3 \n 45 \n 3434 \n 5656565 \n",
    "3\n45\t3434\t5656565\n",
    "3\n\n45\n\n3434\n5656565\n",
])
suite.add_many("11_state", [
    document([7] * 50),
    document([1, 2, 3] * 40),
])
suite.add_many("12_numeric", [
    document([LIMIT - 3]),
    document([2147483647, 2147483648, 4294967295, 4294967296]),
    document([922337203685477580]),
])
suite.add("13_long_run", "thousand_off_by_one", document([LIMIT - 1] * 1000))
suite.add("14_extreme", "combined_maxima",
          document(([1, LIMIT, LIMIT - 1, LIMIT // 2, 3, LIMIT - 2] * 167)[:1000]))
suite.add("15_envelope", "no_final_newline", "3\n45\n3434\n5656565", raw=True)
suite.add("15_envelope", "leading_zeros",
          "3\n000000000000000045\n0000000000003434\n00000000005656565\n")
suite.add("15_envelope", "trailing_spaces", "3\n45   \n3434  \n5656565 \n")
suite.add("15_envelope", "crlf", "2\r\n1000000000000000000\r\n999999999999999999\r\n")
suite.add_many("18_precision", [
    document([LIMIT - 5, LIMIT - 4]),
    document([536870911, 536870912, 1073741824]),
])
suite.add_many("20_heuristic_trap", [
    document([4]),
    document([5]),
    document([LIMIT - 7]),
    document([LIMIT - 8]),
])
suite.skip("16_recursion", "the solution is one arithmetic pass with no recursion at all")
suite.skip("17_memory", "only two scalar values are stored, so memory is constant")
suite.skip("19_collision", "no hashing or keyed containers are used in the arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
