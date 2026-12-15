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
SAMPLE = "2\n1\n2\n"


def is_prime(value):
    if value < 2:
        return False
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 1
    return True


DIGITS = range(1, 10)
ADJ = [[1 if is_prime(a + b) else 0 for b in DIGITS] for a in DIGITS]


def mat_mul(left, right):
    size = len(left)
    return [[sum(left[i][k] * right[k][j] for k in range(size)) % MOD
             for j in range(size)] for i in range(size)]


TRANS = [[0] * 10 for _ in range(10)]
for i in range(9):
    for j in range(9):
        TRANS[i][j] = ADJ[i][j]
for j in range(9):
    TRANS[9][j] = sum(ADJ[i][j] for i in range(9)) % MOD
TRANS[9][9] = 1

POWERS = [TRANS]
for _ in range(29):
    POWERS.append(mat_mul(POWERS[-1], POWERS[-1]))

CACHE = {1: 4}


def answer(n):
    if n in CACHE:
        return CACHE[n]
    vector = [sum(ADJ[i]) % MOD for i in range(9)] + [33]
    exponent = n - 2
    bit = 0
    while exponent:
        if exponent & 1:
            power = POWERS[bit]
            vector = [sum(power[i][j] * vector[j] for j in range(10)) % MOD
                      for i in range(10)]
        exponent >>= 1
        bit += 1
    CACHE[n] = vector[9]
    return vector[9]


assert answer(1) == 4 and answer(2) == 33 and answer(3) == 130
assert answer(4) == 454 and answer(5) == 1545 and answer(10) == 663370
assert answer(10 ** 9) == 757510247


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = [str(answer(int(tokens[index + 1]))) for index in range(count)]
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n33\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


generator = random.Random(20261214)
MAX_CASES = [10 ** 9] * 100000
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([999999937] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ITRIX12E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    document([1]),
    document([2]),
    document([3]),
    document([9]),
    document([10]),
])
suite.add_many("03_boundary", [
    document([1, 1]),
    document([2, 2]),
    document([10 ** 9]),
    document([10 ** 9 - 1]),
    document([536870912]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([123456789] * 50),
    document([7, 7, 7, 8, 8, 9]),
    document([1, 10 ** 9] * 25),
])
suite.add_many("05_adversarial", [
    document([10 ** 9] * 1000),
    document([999999937] * 1000),
    document([536870912, 536870911, 536870913] * 100),
    document([10 ** 9 - index for index in range(100)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 10 ** 9) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_thousand_near_max", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1 \n 2 \n",
    "2\r\n1\r\n2\r\n",
    "\n\n2\n\n1\n\n2\n\n",
    "2\t1\t2\n",
])
suite.add("10_format", "no_final_newline", "2\n1\n2", raw=True)
suite.add_many("11_state", [
    document([1, 2, 10 ** 9, 1, 2, 10 ** 9]),
    document([10 ** 9] * 3 + [1] * 3),
    document([123456789] * 3),
])
suite.add_many("12_numeric", [
    document([10 ** 9] * 10),
    document([10 ** 9 - 1, 10 ** 9, 999999999]),
    document([536870912, 536870911, 536870913]),
])
suite.add("13_long_run", "five_thousand_max", document([10 ** 9] * 5000))
suite.add("14_extreme", "combined_maxima", document([1, 10 ** 9] * 500 + [10 ** 9]))
suite.add_many("15_envelope", [
    "1\n0000000001\n",
    "2\n0000000001\n0000000002\n",
    "1\r\n1000000000\r\n",
    "1\n999999999 \n",
])
suite.add("15_envelope", "eof_no_newline", "1\n42", raw=True)
suite.skip("16_recursion", "the algorithm is iterative matrix exponentiation with no recursion")
suite.skip("17_memory", "the state is one 10x10 matrix and a ten element vector")
suite.skip("18_precision", "all arithmetic is exact modulo 1000000007 in 64-bit integers")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the arithmetic")
suite.skip("20_heuristic_trap", "the linear recurrence is exact with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
