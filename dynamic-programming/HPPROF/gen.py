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

SAMPLE = "12\n"


def valid_token(token):
    if not token or len(token) > 2:
        return False
    return (token == "0" or token[0] != "0") and int(token) <= 20


def oracle(text):
    token = text.split()[0]

    def walk(position):
        if position == len(token):
            return 1
        total = 0
        for size in (1, 2):
            if valid_token(token[position:position + size]):
                total += walk(position + size)
        return total

    return f"{walk(0)}\n"


def dp_count(token):
    ways = [0] * (len(token) + 1)
    ways[0] = 1
    for index in range(len(token)):
        ways[index + 1] += ways[index]
        if index + 1 < len(token) and token[index] != "0":
            if int(token[index:index + 2]) <= 20:
                ways[index + 2] += ways[index]
    return ways[len(token)]


assert oracle(SAMPLE) == "2\n"
assert oracle("111\n") == "3\n"
assert oracle("101\n") == "2\n"

for length in range(1, 7):
    for digits in range(4 ** length):
        value = digits
        token = ""
        for _ in range(length):
            token += "0123"[value % 4]
            value //= 4
        assert dp_count(token) == int(oracle(token)), token


def document(token):
    return f"{token}\n"


MAX_INPUT = document("9" * 19)
MAX_OUTPUT = document("1" * 19)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "6765\n"

suite = Suite("HPPROF", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("0"),
    document("1"),
    document("9"),
    document("20"),
    document("21"),
    document("10"),
    document("01"),
    document("00"),
])
suite.add_many("03_boundary", [
    document("19"),
    document("200"),
    document("201"),
    document("100"),
    document("202"),
    document("120"),
    document("102"),
    document("220"),
])
suite.add_many("04_structured", [
    document("1111111111"),
    document("2222222222"),
    document("0" * 19),
    document("1212121212121212121"),
    document("1234567890123456789"),
    document("9876543210987654321"),
])
suite.add_many("05_adversarial", [
    document("1111111111111111112"),
    document("111111111111111111"),
    document("2020202020202020202"),
    document("1010101010101010101"),
    document("2121212121212121212"),
])
suite.random_cases(lambda rng, count: document(
    "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(1, 19)))),
    seeds=32)


def exhaustive_blocks():
    tokens = [a + b + c + d for a in "567" for b in "567"
              for c in "567" for d in "567"]
    for index in range(0, len(tokens), 10):
        for offset, token in enumerate(tokens[index:index + 10]):
            yield f"g{index + offset:03d}", document(token)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "nineteen_nines", MAX_INPUT)
suite.add("09_max_output", "nineteen_ones", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 12 \n",
    "12\r\n",
    "\t111\t\n",
    "0012\n",
])
suite.add("10_format", "no_final_newline", "101", raw=True)
suite.add_many("11_state", [
    document("1212"),
    document("1111"),
    document("2020"),
    document("1010"),
    document("2121"),
])
suite.add_many("12_numeric", [
    document("9" * 18),
    document("19" * 9 + "1"),
    document("20" * 9 + "1"),
])
suite.add_many("13_long_run", [
    document("5" * 19),
    document("2" * 19),
    document("8" * 19),
])
suite.add("14_extreme", "eighteen_ones_zero", document("1" * 18 + "0"))
suite.add_many("15_envelope", [
    " 1111111111111111111\t\n",
    "\r\n12\r\n",
])
suite.skip("16_recursion", "the solution is an iterative digit DP with no recursion")
suite.skip("17_memory", "the whole state is one 32-cell counter array over at most 19 digits")
suite.skip("18_precision", "every count is at most Fibonacci(20) = 6765, exact in 64 bits")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the DP")
suite.add_many("20_heuristic_trap", [
    document("11111"),
    document("2011"),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
