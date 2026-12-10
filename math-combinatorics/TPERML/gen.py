#!/usr/bin/env python3
import itertools
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_IN = """12
2 1 1
3 3 3
4 16 3
4 5 9
2 1 1
2 1 1
3 5 1
5 91 7
2 1 1
5 100 7
3 5 1
2 1 1
"""

SAMPLE_OUT = """2 1

2 3 1
3 1 2
3 2 1

3 4 1 2
3 4 2 1
4 1 2 3

1 4 3 2
2 1 3 4
2 1 4 3
2 3 1 4
2 3 4 1
2 4 1 3
2 4 3 1
3 1 2 4
3 1 4 2

2 1

2 1

3 2 1

4 5 1 3 2
4 5 2 1 3
4 5 2 3 1
4 5 3 1 2
4 5 3 2 1
5 1 2 3 4
5 1 2 4 3

2 1

5 1 4 2 3
5 1 4 3 2
5 2 1 3 4
5 2 1 4 3
5 2 3 1 4
5 2 3 4 1
5 2 4 1 3

3 2 1

2 1

"""


def digits_from_index(index, element_count):
    digits = {1: 0}
    for divisor in range(element_count, 1, -1):
        digit, index = divmod(index, math.factorial(divisor - 1))
        digits[divisor] = digit
    return digits


def permutation_from_digits(digits, element_count):
    available = list(range(1, element_count + 1))
    result = []
    for position in range(element_count):
        result.append(available.pop(digits[element_count - position]))
    return result


def advance_digits(digits, element_count):
    divisor = 2
    while divisor <= element_count:
        digits[divisor] += 1
        if digits[divisor] < divisor:
            return True
        digits[divisor] = 0
        divisor += 1
    return False


def encode_case(element_count, index, perm_count):
    digits = digits_from_index(index, element_count)
    lines = []
    for _ in range(perm_count):
        perm = permutation_from_digits(digits, element_count)
        lines.append(" ".join(map(str, perm)))
        if not advance_digits(digits, element_count):
            digits = digits_from_index(0, element_count)
    return lines


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for _ in range(case_count):
        element_count = int(tokens[cursor]); cursor += 1
        index = int(tokens[cursor]); cursor += 1
        perm_count = int(tokens[cursor]); cursor += 1
        lines.extend(encode_case(element_count, index, perm_count))
        lines.append("")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert encode_case(2, 0, 3) == ["1 2", "2 1", "1 2"]
assert encode_case(3, 5, 2) == ["3 2 1", "1 2 3"]
assert encode_case(3, 4, 2) == ["3 1 2", "3 2 1"]
assert encode_case(4, math.factorial(4) - 1, 2) == ["4 3 2 1", "1 2 3 4"]

for element_count in range(2, 6):
    all_perms = [" ".join(map(str, perm)) for perm in itertools.permutations(range(1, element_count + 1))]
    for index in range(len(all_perms)):
        assert encode_case(element_count, index, 1) == [all_perms[index]]
    for index in range(len(all_perms) - 2):
        assert encode_case(element_count, index, 3) == all_perms[index:index + 3]


def write(name, cases):
    input_text = str(len(cases)) + "\n" + "".join(
        f"{element_count} {index} {perm_count}\n"
        for element_count, index, perm_count in cases)
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


sample_cases = [tuple(map(int, line.split())) for line in SAMPLE_IN.splitlines()[1:]]
write("1_sample", sample_cases)

rng = random.Random(20261129)
edges = [
    (2, 0, 1), (2, 1, 1), (2, 1, 100), (2, 0, 100),
    (3, 0, 100), (3, 5, 100), (4, 23, 100),
    (100, 0, 1), (100, math.factorial(100) - 1, 1),
    (100, math.factorial(100) - 1, 100),
    (100, 0, 100), (50, math.factorial(50) // 7, 100),
]
write("2_edges", edges)

wide = []
for element_count in (5, 20, 50, 100):
    factorial = math.factorial(element_count)
    for fraction in (0, 1, 2, 7, factorial // 2, factorial - 1):
        wide.append((element_count, fraction, 100))
write("3_wide", wide)

random_cases = []
for _ in range(120):
    element_count = rng.randint(2, 100)
    index = rng.randrange(math.factorial(element_count))
    random_cases.append((element_count, index, rng.randint(1, 100)))
write("4_random", random_cases)

io_cases = []
for _ in range(400):
    element_count = 100
    index = rng.randrange(math.factorial(element_count))
    io_cases.append((element_count, index, 100))
write("5_io", io_cases)
