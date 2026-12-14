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

SAMPLE = "8\n3 4\n3 100\n4 3\n5 12\n6 7\n7 239\n8 17\n9 500\n"
MAX_N = 10 ** 200
MAX_CASES = 10 ** 4


def nth_term(k, n):
    value = 0
    place = 1
    while n:
        if n & 1:
            value += place
        place *= k
        n >>= 1
    return value


for base in range(3, 10):
    for rank in range(1, 300):
        assert int(bin(rank)[2:], base) == nth_term(base, rank), (base, rank)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        base = int(tokens[position])
        rank = int(tokens[position + 1])
        position += 2
        lines.append(str(int(bin(rank)[2:], base)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n981\n5\n150\n43\n958399\n4097\n48426822\n"


def document(cases):
    text = f"{len(cases)}\n"
    for base, rank in cases:
        text += f"{base} {rank}\n"
    return text


MAX_INPUT = document([(3, MAX_N)] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(9, MAX_N)] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
EXTREME = document([(9 if index % 2 == 0 else 3, MAX_N)
                    for index in range(MAX_CASES)])
ADVERSARIAL = document([(9, MAX_N - index % 2) for index in range(1000)])

suite = Suite("INCPOWK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(base, 1)]) for base in range(3, 10)
] + [
    document([(3, 2)]),
    document([(9, 2)]),
    document([(9, 3)]),
])
suite.add_many("03_boundary", [
    document([(3, MAX_N)]),
    document([(9, MAX_N)]),
    document([(3, MAX_N - 1)]),
    document([(9, MAX_N - 1)]),
    document([(4, MAX_N)]),
    document([(9, MAX_N // 2)]),
])
suite.add_many("04_structured", [
    document([(3, int("1" * 200))]),
    document([(9, int("1" * 200))]),
    document([(5, 2 ** 664)]),
    document([(7, int("10" * 100))]),
    document([(8, int("1" + "0" * 199))]),
    document([(6, int("9" * 200))]),
])
suite.add_many("05_adversarial", [ADVERSARIAL])
suite.add_many("10_format", [
    " 1 \n 9 \n 123456789 \n",
    "2\n\n3 4\n\n9 5\n\n",
    "1\n9\t999999999999999999999999999999\n",
])
suite.add_many("11_state", [
    document([(3, 5), (3, 5)]),
    document([(3, 5), (9, 5)]),
    document([(9, 5), (3, 5)]),
])
suite.add("12_numeric", "largest_pair", document([(9, MAX_N), (3, MAX_N)]))
suite.add("13_long_run", "one_repeated", document([(3, 1)] * MAX_CASES))
suite.add("14_extreme", "alternating_bases", EXTREME)
suite.add("15_envelope", "no_final_newline", "1\n3 4", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t4\n")
suite.add("15_envelope", "crlf", "1\r\n3\r\n4\r\n")
suite.add("15_envelope", "trailing_spaces", "1\n3 4   \n")
suite.add("15_envelope", "leading_zeros", "1\n3 0004\n")
suite.skip("16_recursion", "there is no recursive call; digits are processed iteratively")
suite.skip("17_memory", "the largest value has 635 digits, held in 128 fixed limbs")
suite.skip("18_precision", "all arithmetic is exact integer limb arithmetic without rounding")
suite.skip("19_collision", "no hashing, maps or keyed structures are used in the solution")
suite.skip("20_heuristic_trap", "the binary-digit mapping is exact, no greedy or heuristic choice exists")

suite.add("08_max_input", "max_cases_max_digits", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_nines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)


def random_document(rng, count):
    cases = []
    for _ in range(count):
        base = rng.randint(3, 9)
        digit_count = rng.randint(1, 201)
        if digit_count == 201:
            rank = MAX_N
        else:
            rank = rng.randint(10 ** (digit_count - 1), 10 ** digit_count - 1)
        cases.append((base, rank))
    return document(cases)


suite.random_cases(lambda rng, count: random_document(rng, rng.randint(1, 20)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(base, rank) for base in range(3, 6) for rank in range(1, 13)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
