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

SAMPLE = "4\n2 1 5\n3 6 12\n4 1 10\n4 2 10\n"


def combine(left, right, size, modulus):
    product = [0] * (2 * size - 1)
    for first in range(size):
        value = left[first]
        if value:
            for second in range(size):
                product[first + second] += value * right[second]
    for degree in range(2 * size - 2, size - 1, -1):
        value = product[degree] % modulus
        if value:
            for offset in range(1, size + 1):
                product[degree - offset] += value
        product[degree] = 0
    return [product[degree] % modulus for degree in range(size)]


def term(size, index, modulus):
    if index < size:
        return index % modulus
    polynomial = [1] + [0] * (size - 1)
    basis = [0] * size
    basis[1] = 1
    exponent = index
    while exponent:
        if exponent & 1:
            polynomial = combine(polynomial, basis, size, modulus)
        basis = combine(basis, basis, size, modulus)
        exponent >>= 1
    return sum(position * polynomial[position] for position in range(size)) % modulus


def brute(size, index):
    values = list(range(size))
    if index < size:
        return index
    window = sum(values)
    for position in range(size, index + 1):
        values.append(window)
        window += window - values[position - size]
    return values[index]


for trial in range(200):
    generator = random.Random(9100 + trial)
    size = generator.randint(2, 7)
    index = generator.randint(0, 200)
    assert term(size, index, 10 ** 8) == brute(size, index) % (10 ** 8), (size, index)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    test_count = int(tokens[position])
    position += 1
    for _ in range(test_count):
        size = int(tokens[position])
        digits = int(tokens[position + 1])
        index = int(tokens[position + 2])
        position += 3
        lines.append(str(term(size, index, 10 ** digits)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5\n778\n6\n16\n"


def document(cases):
    text = f"{len(cases)}\n"
    for size, digits, index in cases:
        text += f"{size} {digits} {index}\n"
    return text


MAX_INPUT = document([(30, 8, 1000000000)] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def eight_digit_case(size):
    modulus = 10 ** 8
    index = 1000000000
    while term(size, index, modulus) < 10 ** 7:
        index -= 1
    return (size, 8, index)


MAX_OUTPUT = document([eight_digit_case(size) for size in range(30, 20, -1)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NACCI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 1, 0)]),
    document([(2, 1, 1)]),
    document([(2, 1, 2)]),
    document([(30, 1, 0)]),
    document([(30, 8, 1)]),
    document([(3, 8, 2)]),
    document([(2, 8, 29)]),
])
suite.add_many("03_boundary", [
    document([(2, 8, 1000000000)]),
    document([(30, 8, 1000000000)]),
    document([(30, 1, 1000000000)]),
    document([(2, 1, 1000000000)]),
    document([(30, 8, 29)]),
    document([(30, 8, 30)]),
    document([(2, 8, 0)]),
])
suite.add_many("04_structured", [
    document([(size, 8, 1000000000) for size in range(2, 12)]),
    document([(size, 8, 1000000000) for size in range(30, 20, -1)]),
    document([(7, 8, 1000000000)] * 10),
    document([(size, min(size, 8), size * 1000) for size in range(2, 12)]),
    document([(2 if position % 2 == 0 else 30, 8, 1000000000 - position)
              for position in range(10)]),
])
suite.add_many("05_adversarial", [
    document([(30, 8, 1000000000 - position) for position in range(10)]),
    document([(29, 8, 999999999 - position) for position in range(10)]),
    document([(30, 8, (1 << 29) + position) for position in range(10)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(2, 30), rng.randint(1, 8), rng.randint(0, 1000000000))
     for _ in range(count)]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    cases = [(size, digits, index) for size in range(2, 5)
             for digits in (1, 2) for index in range(0, 6)]
    for position in range(0, len(cases), 10):
        yield f"g{position:03d}", document(cases[position:position + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_eight_digit_lines", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 2 1 5 \n 3 6 12 \n 4 1 10 \n 4 2 10 \n",
    "4\r\n2 1 5\r\n3 6 12\r\n4 1 10\r\n4 2 10\r\n",
    "\n\n4\n\n2 1 5\n3 6 12\n4 1 10\n4 2 10\n\n",
])
suite.add_many("11_state", [
    document([(7, 8, 123456789), (7, 8, 123456789)]),
    document([(7, 8, 123456789), (7, 8, 987654321)]),
    document([(30, 8, 1000000000), (2, 1, 5)]),
])
suite.add_many("12_numeric", [
    document([(30, 8, 999999999)]),
    document([(29, 8, 1000000000)]),
    document([(30, 7, 1000000000)]),
])
suite.add("13_long_run", "ten_near_max_cases",
          document([(30, 8, 999999999)] * 10))
suite.add("14_extreme", "combined_maxima",
          document([(30, 8, 1000000000), (29, 8, 999999999)]))
suite.add("15_envelope", "no_final_newline", "1\n2 1 5", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t6\t12\n")
suite.add("15_envelope", "leading_zeros", "1\n02 01 0005\n")
suite.add("15_envelope", "trailing_spaces", "1\n4 2 10   \n")
suite.add("15_envelope", "crlf_pair", "2\r\n2 1 5\r\n4 2 10\r\n")
suite.skip("16_recursion", "the solution iterates the bits of L; there is no recursion to deepen")
suite.skip("17_memory", "the whole state is one 30 by 30 matrix of 64-bit words")
suite.skip("18_precision", "all arithmetic is exact integers modulo 10^K, with no rounding")
suite.skip("19_collision", "no hashing is used; the recurrence is exact integer arithmetic")
suite.skip("20_heuristic_trap", "matrix exponentiation is exact, so there is no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
