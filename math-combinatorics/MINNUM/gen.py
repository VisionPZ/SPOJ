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

SAMPLE = "11\n1\n-1\n"
LIMIT = 10 ** 31


def formula(text):
    return (int(text) + 8) // 9


def oracle(text):
    lines = []
    for token in text.split():
        if token == "-1":
            break
        lines.append(str(formula(token)))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "2\n1\n"
assert oracle("0\n-1\n") == "0\n"
assert oracle("9\n10\n-1\n") == "1\n2\n"
assert oracle("-1\n") == ""


def document(values):
    return "".join(f"{value}\n" for value in values) + "-1\n"


generator = random.Random(20261214)
MAX_LINES = 20000
MAX_INPUT = document([str(generator.randint(10 ** 30, LIMIT)) for _ in range(MAX_LINES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([str(LIMIT)] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MINNUM", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["0"]),
    "-1\n",
    document(["1"]),
    document(["9"]),
    document(["10"]),
])
suite.add_many("03_boundary", [
    document(["8", "9", "10", "17", "18", "19", "26", "27", "28"]),
    document([str(LIMIT - 1), str(LIMIT)]),
    document([str(10 ** 30), str(10 ** 30 - 1)]),
    document([str(9 * 10 ** 30 - 1), str(9 * 10 ** 30), str(9 * 10 ** 30 + 1)]),
])
suite.add_many("04_structured", [
    document([str(value) for value in range(1, 101)]),
    document([str(value) for value in range(100, 0, -1)]),
    document(["7"] * 50),
    document([str(value % 10) for value in range(200)]),
    document([str(value) for value in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(["9" * 31]),
    document(["1" + "0" * 30]),
    document([str(LIMIT)]),
    document([str(LIMIT - 2), str(LIMIT), str(LIMIT - 1)]),
])


def random_number(rng):
    digits = rng.randint(1, 32)
    if digits == 1:
        return str(rng.randint(0, 9))
    low = 10 ** (digits - 1)
    high = min(10 ** digits - 1, LIMIT)
    return str(rng.randint(low, high))


suite.random_cases(lambda rng, count: document(
    [random_number(rng) for _ in range(rng.randint(1, max(1, count)))]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    for start in range(0, 100, 10):
        yield f"g{start:03d}", document([str(value) for value in range(start, start + 10)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_numbers", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_thousand_maxima", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 11 \n 1 \n -1 \n",
    "11\r\n1\r\n-1\r\n",
    "11\t1\t-1\t\n",
    "11 1\n-1\n",
])
suite.add_many("11_state", [
    document(["11", "11"]),
    document(["1", "11", "1"]),
    document(["19", "18", "17"]),
    document([str(LIMIT), "5", str(LIMIT)]),
])
suite.add_many("12_numeric", [
    document([str(LIMIT - 3), str(LIMIT)]),
    document(["0", str(LIMIT), "9", str(LIMIT - 1)]),
])
suite.add("13_long_run", "thousand_maxima", document([str(LIMIT)] * 1000))
suite.add("14_extreme", "combined_maxima",
          document([str(LIMIT), str(LIMIT - 1), str(10 ** 30), "9" * 31, "0", "1", "8", "9"]))
suite.add("15_envelope", "no_final_newline", "11\n1\n-1", raw=True)
suite.add_many("15_envelope", [
    "00011\n0001\n0000\n-1\n",
    "11\t1\r\n-1\r\n",
])
suite.add("18_precision", "quotient_carry",
          document([str(9 * 10 ** 30 - 2), str(9 * 10 ** 30 + 2)]))
suite.add("18_precision", "small_rounding", document([str(value) for value in range(80, 92)]))
suite.skip("16_recursion", "each number is one linear left-to-right pass with no recursion")
suite.skip("17_memory", "one fixed 256-byte buffer per number is the whole state")
suite.skip("19_collision", "no hashing is used anywhere; decimal digits are compared directly")
suite.skip("20_heuristic_trap", "ceil(N/9) is a lower bound that is always attainable, no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
