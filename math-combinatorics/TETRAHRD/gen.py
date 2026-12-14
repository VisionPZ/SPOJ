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
MAX_N = 1000000000
SAMPLE = "2\n1 2\n1919 5393\n"

BASE = (
    (1, 1, 1, 1, 0),
    (1, 0, 0, 0, 0),
    (0, 1, 0, 0, 0),
    (0, 0, 1, 0, 0),
    (1, 1, 1, 1, 1),
)


def mat_mul(left, right):
    return tuple(
        tuple(sum(left[row][k] * right[k][column] for k in range(5)) % MOD
              for column in range(5))
        for row in range(5)
    )


def mat_vec(matrix, vector):
    return tuple(sum(matrix[row][k] * vector[k] for k in range(5)) % MOD
                 for row in range(5))


POWERS = [BASE]
for _ in range(30):
    POWERS.append(mat_mul(POWERS[-1], POWERS[-1]))

PREFIX = {}


def prefix(n):
    if n < 3:
        return 0
    if n not in PREFIX:
        state = (1, 0, 0, 0, 1)
        exponent = n - 3
        bit = 0
        while exponent:
            if exponent & 1:
                state = mat_vec(POWERS[bit], state)
            exponent >>= 1
            bit += 1
        PREFIX[n] = state[4]
    return PREFIX[n]


def answer(m, n):
    return (prefix(n) - prefix(m - 1)) % MOD


def brute_values(limit):
    values = [0, 0, 0, 1]
    while len(values) < limit:
        values.append(sum(values[-4:]) % MOD)
    return values


VALUES = brute_values(300)
RUNNING = []
total = 0
for value in VALUES:
    total = (total + value) % MOD
    RUNNING.append(total)
for index in range(len(VALUES)):
    assert prefix(index) == RUNNING[index], index
for low in range(0, 80):
    for high in range(low, 80):
        expected = (RUNNING[high] - (RUNNING[low - 1] if low else 0)) % MOD
        assert answer(low, high) == expected, (low, high)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    position = 1
    for _ in range(count):
        low = int(tokens[position])
        high = int(tokens[position + 1])
        position += 2
        lines.append(str(answer(low, high)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "0\n66616\n"


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{low} {high}\n" for low, high in pairs)


MAX_INPUT = document([(MAX_N, MAX_N)] * 4000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

generator = random.Random(20261214)
top = prefix(MAX_N)
OUTPUT_PAIRS = []
while len(OUTPUT_PAIRS) < 4000:
    low = generator.randint(1, MAX_N)
    if (top - prefix(low - 1)) % MOD >= 100000000:
        OUTPUT_PAIRS.append((low, MAX_N))
MAX_OUTPUT = document(OUTPUT_PAIRS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TETRAHRD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 0)]),
    document([(0, 1)]),
    document([(1, 2)]),
    document([(2, 3)]),
    document([(3, 3)]),
    document([(0, 3)]),
    document([(3, 4)]),
])
suite.add_many("03_boundary", [
    document([(0, MAX_N)]),
    document([(MAX_N, MAX_N)]),
    document([(MAX_N - 1, MAX_N)]),
    document([(1, MAX_N)]),
    document([(0, 2)]),
    document([(4, 4)]),
])
suite.add_many("04_structured", [
    document([(index, index) for index in range(100)]),
    document([(index, 100) for index in range(101)]),
    document([(100 - index, 100) for index in range(101)]),
    document([(index % 7, index % 7 + index) for index in range(200)]),
    document([(index % 2, 200 + index) for index in range(200)]),
])
suite.add_many("05_adversarial", [
    document([(0, MAX_N)] * 4000),
    document([(MAX_N - index, MAX_N) for index in range(4000)]),
    document([(index, MAX_N - index) for index in range(4000)]),
])


def random_block(rng, count):
    pairs = []
    for _ in range(count):
        low = rng.randint(0, MAX_N)
        high = rng.randint(low, MAX_N)
        pairs.append((low, high))
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=50)


def exhaustive_blocks():
    pairs = [(low, high) for low in range(9) for high in range(low, 9)]
    for index in range(0, len(pairs), 10):
        yield f"g{index:03d}", document(pairs[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_limit", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 0 3 \n",
    "1\r\n0 4\r\n",
    "2\n\n5 6\n\n7 8\n\n",
    "1\n0  9\n",
])
suite.add_many("11_state", [
    document([(5, 9), (5, 9), (5, 9)]),
    document([(9, 9), (5, 9)]),
    document([(MAX_N, MAX_N), (0, MAX_N), (MAX_N, MAX_N)]),
])
suite.add_many("12_numeric", [
    document([(MAX_N, MAX_N), (MAX_N - 1, MAX_N), (536870912, 536870912)]),
    document([(0, 536870912), (536870912, MAX_N), (999999937, MAX_N)]),
])
suite.add("13_long_run", "near_limit", document([(MAX_N - 12345, MAX_N)] * 4000))
suite.add("14_extreme", "mixed_maxima", document([(0, MAX_N), (MAX_N, MAX_N)] * 2000))
suite.add("15_envelope", "no_final_newline", "1\n0 3", raw=True)
suite.add_many("15_envelope", [
    "1\n\t0\t4\t\n",
    "1\n000000000 000000003\n",
    "1\n0 5   \n",
])
suite.skip("16_recursion", "the matrix exponentiation loop is iterative with no recursion")
suite.skip("17_memory", "the solution stores 31 five-by-five matrices and one state vector")
suite.skip("18_precision", "every value is an exact integer residue modulo 1000000007")
suite.skip("19_collision", "no hash table, string key or pointer value appears in the solution")
suite.skip("20_heuristic_trap", "the linear recurrence is solved exactly with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
