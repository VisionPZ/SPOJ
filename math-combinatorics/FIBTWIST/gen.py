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

SAMPLE = "3\n5 20\n10 77\n15 111\n"
MODULUS_MAX = 10**9


def exact_term(n):
    if n == 0:
        return 0
    if n == 1:
        return 1
    previous, current = 0, 1
    for step in range(2, n + 1):
        previous, current = current, current + previous + step - 1
    return current


def multiply(left, right, modulus):
    rows = len(left)
    inner_size = len(right)
    columns = len(right[0])
    product = [[0] * columns for _ in range(rows)]
    for row in range(rows):
        for inner in range(inner_size):
            factor = left[row][inner]
            if factor == 0:
                continue
            for column in range(columns):
                product[row][column] = (
                    product[row][column] + factor * right[inner][column]
                ) % modulus
    return product


TRANSITION = [[1, 1, 1, 0], [1, 0, 0, 0], [0, 0, 1, 1], [0, 0, 0, 1]]
START = [[0], [1], [0], [1]]


def term_mod(n, modulus):
    state = START
    base = TRANSITION
    power = n
    while power:
        if power & 1:
            state = multiply(base, state, modulus)
        base = multiply(base, base, modulus)
        power >>= 1
    return state[0][0] % modulus


for small in range(0, 300):
    for modulus in (1, 2, 3, 97, 100, 101, 1000, MODULUS_MAX):
        assert term_mod(small, modulus) == exact_term(small) % modulus, (small, modulus)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        modulus = int(tokens[position + 1])
        position += 2
        lines.append(str(term_mod(n, modulus)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "19\n45\n69\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, modulus in cases:
        text += f"{n} {modulus}\n"
    return text


MAX_INPUT = document([(MODULUS_MAX, MODULUS_MAX)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
output_cases = []
probe = MODULUS_MAX
while len(output_cases) < 100:
    if term_mod(probe, MODULUS_MAX) >= 10**8:
        output_cases.append((probe, MODULUS_MAX))
    probe -= 1
MAX_OUTPUT = document(output_cases)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

ZERO_RESIDUES = []
probe = 0
while len(ZERO_RESIDUES) < 3:
    if term_mod(probe, 100) == 0:
        ZERO_RESIDUES.append(probe)
    probe += 1

suite = Suite("FIBTWIST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 100)]),
    document([(1, 100)]),
    document([(2, 100)]),
    document([(3, 100)]),
    document([(0, 100), (1, 100)]),
])
suite.add_many("03_boundary", [
    document([(0, MODULUS_MAX)]),
    document([(MODULUS_MAX, 100)]),
    document([(MODULUS_MAX, MODULUS_MAX)]),
    document([(MODULUS_MAX - 1, 100)]),
    document([(1, MODULUS_MAX)]),
    document([(2, 999999937)]),
])
suite.add_many("04_structured", [
    document([(index, MODULUS_MAX) for index in range(100)]),
    document([(100 - index, MODULUS_MAX) for index in range(100)]),
    document([(MODULUS_MAX - index, 100) for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([(MODULUS_MAX, 100), (MODULUS_MAX - 1, 100), (MODULUS_MAX // 2, 100)]),
    document([(MODULUS_MAX, 999999937), (MODULUS_MAX - 1, 999999937)]),
    document([(n, 100) for n in ZERO_RESIDUES]),
])
suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, MODULUS_MAX), rng.choice([rng.randint(100, MODULUS_MAX), rng.randint(100, 1000)]))
     for _ in range(rng.choice([1, 2, 3, 10, 50, 100]))]),
    seeds=32, per_seed=2)


def exhaustive_blocks():
    yield "small_grid", document([(n, m) for n in range(10) for m in (100, 101, 102)])
    yield "n_100", document([(n, 100) for n in range(20)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "nine_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 5  20 \n 10 77\n 15  111 \n",
    "3\r\n5 20\r\n10 77\r\n15 111\r\n",
    "3\n5\t20\n10\t77\n15\t111\n",
])
suite.add_many("11_state", [
    document([(5, 20)] * 4),
    document([(5, 20), (5, 21), (5, 20), (5, 21)]),
    document([(MODULUS_MAX, 100), (MODULUS_MAX, 101), (MODULUS_MAX, 100), (MODULUS_MAX, 101)]),
])
suite.add_many("12_numeric", [
    document([(MODULUS_MAX, MODULUS_MAX), (MODULUS_MAX - 1, MODULUS_MAX)]),
    document([(MODULUS_MAX, 999999937)]),
])
suite.add("13_long_run", "hundred_varied", document(
    [(MODULUS_MAX, MODULUS_MAX - index) for index in range(100)]))
suite.add("14_extreme", "alternating_maxima",
          document([(MODULUS_MAX, MODULUS_MAX), (0, 100)] * 50))
suite.add("15_envelope", "no_final_newline", "2\n5 20\n10 77", raw=True)
suite.add_many("15_envelope", [
    "2\n5\t20\n10\t77\n",
    "2\n5 20 \n10 77 \n",
])
suite.add_many("16_recursion", [
    document([(2**29, MODULUS_MAX)]),
    document([(2**29 - 1, 999999937)]),
])
suite.skip("17_memory", "the algorithm keeps a constant number of 64-bit words")
suite.skip("18_precision", "all arithmetic is exact integer modulo, with no floating point")
suite.skip("19_collision", "no hashing or associative lookup is used anywhere")
suite.skip("20_heuristic_trap", "the closed form is exact, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
