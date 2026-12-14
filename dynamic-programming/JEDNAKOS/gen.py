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

sys.setrecursionlimit(20000)

SAMPLE = ["143175=120\n", "5025=30\n", "999899=125\n"]


def parse_equation(text):
    equals = text.index('=')
    left = text[:equals]
    digits = ''.join(ch for ch in left if '0' <= ch <= '9')
    rest = text[equals + 1:]
    start = 0
    while start < len(rest) and not ('0' <= rest[start] <= '9'):
        start += 1
    end = start
    while end < len(rest) and '0' <= rest[end] <= '9':
        end += 1
    return digits, int(rest[start:end])


def brute(digits, target):
    count = len(digits)
    memo = {}

    def best(position, remaining):
        if position == count:
            return 0 if remaining == 0 else 10 ** 9
        key = (position, remaining)
        if key in memo:
            return memo[key]
        value = 0
        result = 10 ** 9
        for end in range(position, count):
            value = value * 10 + int(digits[end])
            if value > remaining:
                break
            tail = best(end + 1, remaining - value)
            if tail + 1 < result:
                result = tail + 1
        memo[key] = result
        return result

    return best(0, target)


def oracle(text):
    digits, target = parse_equation(text)
    return f"{brute(digits, target) - 1}\n"


def split_sum(a, cut_positions):
    parts = []
    start = 0
    for index in range(len(a) - 1):
        if index in cut_positions:
            parts.append(a[start:index + 1])
            start = index + 1
    parts.append(a[start:])
    return sum(int(part) for part in parts)


def document(a, target):
    assert 1 <= target <= 5000
    assert target != int(a)
    return f"{a}={target}\n"


def achievable_sums(a):
    sums = set()
    for mask in range(1 << (len(a) - 1)):
        cuts = {index for index in range(len(a) - 1) if mask >> index & 1}
        sums.add(split_sum(a, cuts))
    return sorted(sums)


assert oracle(SAMPLE[0]) == "2\n"
assert oracle(SAMPLE[1]) == "1\n"
assert oracle(SAMPLE[2]) == "4\n"

MAX_INPUT = document("5000" + "0" * 996, 5000)
MAX_OUTPUT = document("9" * 555, 4995)
assert len(MAX_INPUT) == 1006
assert oracle(MAX_OUTPUT) == "554\n"
assert oracle(document("9" * 554, 4986)) == "553\n"
assert oracle(document("1" + "0" * 999, 1)) == "1\n"
assert oracle(document("25002500" + "0" * 992, 5000)) == "2\n"

suite = Suite("JEDNAKOS", oracle, ROOT, level=2,
              max_input_bytes=1006, max_output_bytes=4)

suite.add("01_sample", "e1", SAMPLE[0])
suite.add("01_sample", "e2", SAMPLE[1])
suite.add("01_sample", "e3", SAMPLE[2])

suite.add_many("02_tiny", [
    "100=1\n",
    "101=2\n",
    "102=3\n",
    "1000=1\n",
])

suite.add_many("03_boundary", [
    document("2" + "0" * 999, 2),
    document("50000", 5000),
])

suite.add_many("04_structured", [
    document("1" * 100, 100),
    document("1234567890" * 10, 450),
    document("9876543210" * 10, 450),
    document("1111122222" * 10, 150),
])

suite.add_many("05_adversarial", [
    document("9" * 500, split_sum("9" * 500, set(range(499)) - {0, 2, 4, 6, 8, 10})),
    document("1" + "0" * 998 + "1", 2),
    document("5050505050" * 10, 250),
])


def random_block(rng, attempts):
    for _ in range(attempts):
        length = rng.randint(5, 14)
        a = str(rng.randint(1, 9)) + ''.join(
            str(rng.randint(0, 9)) for _ in range(length - 1))
        cuts = {index for index in range(length - 1) if rng.random() < 0.45}
        target = split_sum(a, cuts)
        if 1 <= target <= 5000 and target != int(a):
            return document(a, target)
    length = rng.randint(5, 14)
    a = str(rng.randint(1, 9)) + ''.join(
        str(rng.randint(0, 9)) for _ in range(length - 1))
    return document(a, sum(int(ch) for ch in a))


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    index = 0
    for a in range(10, 40):
        for target in achievable_sums(str(a)):
            if 1 <= target <= 5000 and target != a:
                yield f"g{index:03d}", document(str(a), target)
                index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_bytes", MAX_INPUT)
suite.add("09_max_output", "max_answer", MAX_OUTPUT)
suite.add_many("10_format", [
    "  143175 = 120  \n",
    "\n\n143175=120\n",
    "143175=120\n\n",
])
suite.add_many("11_state", [
    "143175=120\n143175=120\n",
    "5025=30\n143175=120\n",
])
suite.add_many("12_numeric", [
    "5000=5\n",
    "999999=54\n",
    "987654321=45\n",
])
suite.add("13_long_run", "long_nines", document("9" * 554, 4986))
suite.add("14_extreme", "combined_maxima", document("4999" + "0" * 995 + "1", 5000))
suite.add("15_envelope", "no_final_newline", "143175=120", raw=True)
suite.add_many("15_envelope", [
    "143175\t=\t120\n",
    "143175=120\r\n",
    "1005=6\n",
    "143175=120   \n",
])
suite.add("17_memory", "max_state", document("25002500" + "0" * 992, 5000))
suite.add_many("20_heuristic_trap", [
    "1234=37\n",
    "105=6\n",
])
suite.skip("16_recursion", "the digit DP is iterative over positions, so no recursion depth exists")
suite.skip("18_precision", "every value is an exact integer below 5001, with no division or rounding")
suite.skip("19_collision", "the DP indexes flat arrays by digit position and sum, so no hashing exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
